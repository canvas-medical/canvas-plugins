from __future__ import annotations

import ast
import base64
import builtins
import json
import os
import sys
import tarfile
import tempfile
from collections.abc import Collection, Iterable
from pathlib import Path
from pprint import pprint
from typing import Any, cast
from urllib.parse import urljoin

import click
import requests
import typer
from cookiecutter.exceptions import OutputDirExistsException
from cookiecutter.main import cookiecutter
from jsonschema import ValidationError

from canvas_cli.apps.auth.utils import get_default_host, get_or_request_api_token
from canvas_cli.apps.platform.client import PlatformClient, PlatformError
from canvas_cli.apps.platform.routing import managed_instance
from canvas_cli.apps.plugin import plugin_lint
from canvas_cli.apps.plugin.plugin_lint import lint_plugin
from canvas_cli.utils.context import context
from canvas_cli.utils.platform_notice import print_install_deprecation
from canvas_cli.utils.validators import validate_manifest_file
from canvas_sdk.agents import ToolRegistry
from canvas_sdk.agents.grant import grant_problems
from plugin_runner.plugin_runner import sandbox_plugin_handlers
from plugin_runner.sandbox import collect_missing_attribute_reads

ONE_MEGABYTE = 1024 * 1024
LICENSE_MAX_BYTES = 100 * 1024
LICENSE_MISSING = (
    "catalog offers sets customize true, so the plugin needs a LICENSE file, "
    "named exactly LICENSE, beside CANVAS_MANIFEST.json."
)


def plugin_url(host: str, *paths: str) -> str:
    """Generates the plugin url for managing plugins in a Canvas instance."""
    join = "/".join(["plugin-io/plugins", "/".join(paths or [])])
    join = join if join.endswith("/") else join + "/"

    return urljoin(host, join)


PLATFORM_MANAGED_ERROR_CODE = "control_room_managed"


def _print_failure(response: requests.Response) -> None:
    """Print why an instance refused a plugin request.

    An instance refuses to let the CLI change a plugin Canvas Platform deploys,
    and the way to change one of those is through platform.
    """
    try:
        body = response.json()
    except ValueError:
        body = None
    if (
        response.status_code == requests.codes.forbidden
        and isinstance(body, dict)
        and body.get("error_code") == PLATFORM_MANAGED_ERROR_CODE
    ):
        print(
            "This plugin is managed by Canvas Platform on this instance, so the instance "
            "refuses changes made directly. Publish new code with `canvas deploy`, and change "
            "its variables or remove it with `canvas config set --instance` or "
            "`canvas uninstall --instance` while signed in with `canvas login`."
        )
        return
    print(f"Status code {response.status_code}: {response.text}")


def validate_package(package: Path) -> Path:
    """Validate if `package` Path exists and it is a file."""
    if not package.exists():
        raise typer.BadParameter(f"Package {package} does not exist")

    if not package.is_file():
        raise typer.BadParameter(f"Package {package} isn't a file")

    if not package.name.endswith("tar.gz") and not package.name.endswith("whl"):
        raise typer.BadParameter(f"Package {package} needs to be a tar.gz or a whl")

    return package


def _build_package(package: Path) -> Path:
    """Compresses `package` and returns the built archive, ignoring symlinks, hidden folders, and hidden files."""
    package = package.resolve()

    if not package.exists() or not package.is_dir():
        raise typer.BadParameter(f"Couldn't build {package}, not a dir")

    with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tar_file:
        with tarfile.open(tar_file.name, "w:gz") as tar:
            file_count = 0
            file_size_total = 0

            for path, relative in plugin_lint.shipped_files(package):
                file_count += 1

                stat = path.stat()
                file_size_total += stat.st_size

                if stat.st_size > ONE_MEGABYTE:
                    print(
                        f'Warning: >1mb file found: "{path.name}", '
                        "ensure that unneeded files are not included in the "
                        "plugin directory"
                    )

                tar.add(path, arcname=relative, recursive=False)

            if file_count > 100:
                print(
                    "Warning: >100 files found when packaging plugin, "
                    "ensure that unneeded files are not included in the "
                    "plugin directory"
                )

            if file_size_total > ONE_MEGABYTE:
                print(
                    "Warning: >1mb of content found when packaging plugin, "
                    "ensure that unneeded files are not included in the "
                    "plugin directory"
                )

        return Path(tar_file.name)


def _get_name_from_metadata(host: str, token: str, package: Path) -> str | None:
    """Extract metadata from a provided package and return the package name if it exists in the metadata."""
    try:
        with open(package, "rb") as package_file:
            metadata_response = requests.post(
                plugin_url(host, "extract-metadata"),
                headers={"Authorization": f"Bearer {token}"},
                files={"package": package_file},
            )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if metadata_response.status_code != requests.codes.ok:
        print(f"Status code {metadata_response.status_code}: {metadata_response.text}")
        raise typer.Exit(1)

    metadata = metadata_response.json()
    return metadata.get("name")


def _get_meta_class(text: str, classname: str) -> ast.ClassDef | None:
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == classname:
            class_def = node
            for b in class_def.body:
                if isinstance(b, ast.ClassDef) and b.name == "Meta":
                    return b
    return None


def _get_meta_properties(protocol_path: Path, classname: str) -> dict[str, str]:
    meta: dict[str, str] = {}

    if not protocol_path.exists():
        return meta

    meta_class = _get_meta_class(protocol_path.read_text(), classname)
    if not meta_class:
        return meta

    for meta_b in meta_class.body:
        if not isinstance(meta_b, ast.Assign | ast.AnnAssign):
            continue
        targets = [meta_b.target] if isinstance(meta_b, ast.AnnAssign) else meta_b.targets
        target_id = next((t.id for t in targets if isinstance(t, ast.Name)), None)
        if not target_id:
            continue
        if isinstance(meta_b.value, ast.Constant):
            value = meta_b.value.value
        elif isinstance(meta_b.value, ast.List):
            value = [cast(ast.Constant, e).value for e in meta_b.value.elts]  # type: ignore[assignment]
        elif isinstance(meta_b.value, ast.Dict):
            keys = meta_b.value.keys
            values = meta_b.value.values
            value = {  # type: ignore[assignment]
                cast(ast.Constant, k).value: cast(ast.Constant, values[i]).value
                for i, k in enumerate(keys)
            }
        else:
            value = None
        meta[target_id] = value  # type: ignore[assignment]

    return meta


def _get_handlers_with_new_cqm_properties(
    protocol_classes: Iterable[dict[str, Any]], plugin: Path
) -> Iterable[dict[str, Any]] | None:
    """Extract the meta properties of any ClinicalQualityMeasure handlers included in the plugin if they have changed."""
    has_updates = False
    protocol_props = []
    for p in protocol_classes:
        mod, classname = p["class"].split(":")
        mod = mod.replace(f"{plugin.name}.", "").replace(".", "/") + ".py"
        p_path: Path = plugin / mod
        meta = _get_meta_properties(p_path, classname)
        if meta and meta != p.get("meta"):
            has_updates = True
            protocol_props.append(p | {"meta": meta})
        else:
            protocol_props.append(p)

    return protocol_props if has_updates else None


def get_base_plugin_template_path(plugin_type: str) -> Path:
    """Return context's base_plugin_template_path, so it can be used as a Typer default."""
    match plugin_type:
        case "application":
            return context.plugin_template_dir / "application"
        case _:
            return context.plugin_template_dir / context.default_plugin_template_name


def parse_secrets(secrets: builtins.list[str]) -> builtins.list[str]:
    """Parse secrets from the command line, expecting them in the format Key=value."""
    parsed_secrets = []

    for secret in secrets:
        if "=" not in secret:
            raise typer.BadParameter(f"Invalid secret format: '{secret}'. Use key=value.")
        parsed_secrets.append(secret)

    return parsed_secrets


def scaffold(plugin_type: str, prefix: str = "") -> Path:
    """Create a new plugin from the template for ``plugin_type`` and return its directory.

    A ``prefix`` names the package ``<prefix>__<package>``, the prefix `canvas init`
    recommends.
    """
    template = get_base_plugin_template_path(plugin_type)
    extra_context = {"__plugin_prefix": prefix} if prefix else None
    try:
        project_dir = cookiecutter(str(template), extra_context=extra_context)
    except OutputDirExistsException:
        raise typer.BadParameter("The supplied directory already exists") from None

    print(f"Project created in {project_dir}")
    return Path(project_dir)


def _is_bundle(plugin_name: Path) -> bool:
    """Whether the plugin's manifest declares it a bundle of other plugins."""
    manifest = plugin_name / "CANVAS_MANIFEST.json"
    return manifest.is_file() and bool(json.loads(manifest.read_text()).get("bundle"))


def install(
    plugin_name: Path = typer.Argument(..., help="Path to plugin to install"),
    secrets: builtins.list[str] = typer.Option(
        [],
        "--secret",
        callback=parse_secrets,
        help="Sensitive variables to set (treated as sensitive=true), e.g. Key=value",
    ),
    variables: builtins.list[str] = typer.Option(
        [],
        "--variable",
        callback=parse_secrets,
        help="Non-sensitive variables to set, e.g. Key=value",
    ),
    is_enabled: bool = typer.Option(
        True, "--enable/--disable", help="Install the plugin in an enabled or disabled state"
    ),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """Install a plugin into a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or add one to the configuration file")

    print_install_deprecation(host)

    token = get_or_request_api_token(host)

    if not plugin_name.exists():
        raise typer.BadParameter(f"Plugin '{plugin_name}' does not exist")

    if plugin_name.is_dir():
        validate_manifest(plugin_name)
        if _is_bundle(plugin_name):
            raise typer.BadParameter(
                f"Plugin '{plugin_name}' is a bundle, which only Canvas Platform can deploy: "
                "use `canvas deploy`."
            )
        _lint_plugin_static(plugin_name)
        _validate_plugin_loads(plugin_name)
        built_package_path = _build_package(plugin_name)
    else:
        raise typer.BadParameter(f"Plugin '{plugin_name}' needs to be a valid directory")

    # Both --secret and --variable values are sent as base64 "secret" pairs
    # (the sensitive flag is determined by the manifest, not the install command)
    all_vars = secrets + variables
    encoded_secrets = []
    for pair in all_vars:
        encoded = base64.b64encode(pair.encode()).decode()
        encoded_secrets.append(("secret", encoded))

    print(f"Installing plugin: {built_package_path} into {host}")

    url = plugin_url(host)

    print(f"Posting {built_package_path.absolute()} to {url}")

    try:
        data = [("is_enabled", is_enabled)] + encoded_secrets
        with open(built_package_path, "rb") as package:
            r = requests.post(
                url,
                data=data,
                files={"package": package},
                headers={"Authorization": f"Bearer {token}"},
            )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.status_code == requests.codes.created:
        print(f"Plugin {plugin_name} uploaded! Check logs for more details.")

    # If we got a conflict, means there's a duplicate plugin and install can't handle that.
    # So we need to get the plugin-name from the package and call `update` directly
    elif r.status_code == requests.codes.conflict and (
        package_name := _get_name_from_metadata(host, token, built_package_path)
    ):
        print(f"Plugin {package_name} already exists, updating instead...")
        update(package_name, built_package_path, is_enabled=is_enabled, secrets=all_vars, host=host)
    else:
        _print_failure(r)
        raise typer.Exit(1)


def uninstall(
    name: str = typer.Argument(..., help="Plugin name to uninstall"),
    force: bool = typer.Option(
        False, "--force", help="Force uninstallation of the plugin", show_default=False
    ),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """Uninstall a plugin from a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or or add one to the configuration file")

    url = plugin_url(host, name)

    print(f"Uninstalling {name} using {url}")

    token = get_or_request_api_token(host)

    try:
        r = requests.delete(
            url,
            headers={
                "Authorization": f"Bearer {token}",
            },
            params={"force": str(force)},
        )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.status_code == requests.codes.no_content:
        print(f"Plugin {name} successfully uninstalled!")
    else:
        _print_failure(r)
        raise typer.Exit(1)


def enable(
    name: str = typer.Argument(..., help="Plugin name to enable"),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """Enable a plugin from a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or or add one to the configuration file")

    url = plugin_url(host, name)

    print(f"Enabling {name} using {url}")

    token = get_or_request_api_token(host)

    try:
        r = requests.patch(
            url,
            data={"is_enabled": True},
            headers={
                "Authorization": f"Bearer {token}",
            },
        )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.ok:
        print(f"Plugin {name} successfully enabled!")
    else:
        _print_failure(r)
        raise typer.Exit(1)


def disable(
    name: str = typer.Argument(..., help="Plugin name to disable"),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """Disable a plugin from a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or or add one to the configuration file")

    url = plugin_url(host, name)

    print(f"Disabling {name} using {url}")

    token = get_or_request_api_token(host)

    try:
        r = requests.patch(
            url,
            data={"is_enabled": False},
            headers={
                "Authorization": f"Bearer {token}",
            },
        )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.ok:
        print(f"Plugin {name} successfully disabled!")
    else:
        _print_failure(r)
        raise typer.Exit(1)


def _list_from_platform(client: PlatformClient, slug: str, host: str) -> None:
    """Print the plugins Canvas Platform's inventory holds for the managed instance ``slug``.

    A refusal from Platform is shown and never retried on credentials.ini. A 404 with no
    ``code`` means this Platform does not serve the route.
    """
    try:
        inventory = client.installed_plugins(slug)
    except PlatformError as error:
        if error.status == requests.codes.not_found and not error.code:
            raise click.ClickException(
                "Canvas Platform does not list plugins yet. To list them from the instance, "
                "sign out with `canvas logout` (or unset CANVAS_PLATFORM_TOKEN) and use "
                "credentials.ini."
            ) from error
        raise
    collected_at = inventory.get("collected_at")
    if collected_at is None:
        # Platform has never read the instance, so an empty list says nothing about it.
        raise click.ClickException(
            f"Canvas Platform has not read the plugins on {slug} yet. To list them from the "
            "instance, sign out with `canvas logout` (or unset CANVAS_PLATFORM_TOKEN) and use "
            "credentials.ini."
        )
    print(
        f"As of {collected_at} (Canvas Platform inventory)",
        file=sys.stderr,
        flush=True,
    )
    plugins = inventory.get("plugins", [])
    if not plugins:
        print(f"No plugins are currently installed on {host}")
    for plugin in plugins:
        print(
            f"{plugin['name']}@{plugin['version']}\t{'enabled' if plugin['enabled'] else 'disabled'}"
        )


def list(
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """List all plugins from a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or add one to the configuration file")

    if (managed := managed_instance(host, "list")) is not None:
        _list_from_platform(managed.client, managed.slug, host)
        return

    token = get_or_request_api_token(host)
    headers = {"Authorization": f"Bearer {token}"}

    plugins = []
    next_url: str | None = plugin_url(host)

    while next_url:
        try:
            r = requests.get(next_url, headers=headers)
        except requests.exceptions.RequestException:
            print(f"Failed to connect to {host}")
            raise typer.Exit(1) from None

        if r.status_code != requests.codes.ok:
            print(f"Status code {r.status_code}: {r.text}")
            raise typer.Exit(1)

        body = r.json()
        plugins.extend(body.get("results", []))
        next_url = body.get("next")

    if not plugins:
        print(f"No plugins are currently installed on {host}")
    for plugin in plugins:
        print(
            f"{plugin['name']}@{plugin['version']}\t{'enabled' if plugin['is_enabled'] else 'disabled'}"
        )


def list_secrets(
    plugin: str = typer.Argument(..., help="Plugin name to list secrets for"),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """List all secrets from a plugin on a Canvas instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or add one to the configuration file")

    url = plugin_url(host, plugin, "metadata")

    token = get_or_request_api_token(host)

    try:
        r = requests.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
        )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.status_code == requests.codes.ok:
        data = r.json()
        variables_list = data.get("variables", [])

        if variables_list:
            for var in variables_list:
                name = var["name"]
                display = "[set]" if var.get("is_set") else "[not set]"
                annotation = "  (sensitive)" if var.get("sensitive") else ""
                print(f"  {name} = {display}{annotation}")
        elif secrets_list := data.get("secrets", []):
            # Legacy fallback: server doesn't return variables yet
            pprint(secrets_list)
        else:
            print("No variables configured.")
    else:
        print(f"Status code {r.status_code}: {r.text}")
        raise typer.Exit(1)


def set_secrets(
    plugin: str = typer.Argument(..., help="Plugin name to configure"),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
    secrets: builtins.list[str] = typer.Argument(
        ..., callback=parse_secrets, help="Secrets to set, e.g. Key=value"
    ),
) -> None:
    """Configure plugin secrets on a Canvas instance."""
    update(name=plugin, package_path=None, secrets=secrets, host=host, is_enabled=None)


def _find_unreferenced_handlers(plugin_path: Path, manifest_json: dict) -> builtins.list[str]:
    """Find handler classes that aren't referenced in the manifest.

    Uses AST parsing to avoid executing untrusted code during validation.
    """
    # Get all handler/protocol class references from manifest
    components = manifest_json.get("components", {})
    referenced_classes = set()

    # Check both "handlers" and "protocols" keys for backwards compatibility
    for key in ["handlers", "protocols"]:
        for item in components.get(key, []):
            class_ref = item.get("class", "")
            # Store just the class part (module.path:ClassName)
            referenced_classes.add(class_ref)

    # Walk the plugin tree, pruning directories we never want to descend into.
    # Mirrors _build_package's dotfile-skip rule (.venv, .git, .tox, .eggs, ...)
    # so the validator sees the same set of files that ship in the package.
    unreferenced = []
    base_handler_names = {"BaseHandler", "BaseProtocol"}

    def _skip_dir(name: str) -> bool:
        return name.startswith(".") or name in {"__pycache__", "tests", "test"}

    for dirpath, dirnames, filenames in os.walk(plugin_path):
        dirnames[:] = [d for d in dirnames if not _skip_dir(d)]
        for filename in filenames:
            if not filename.endswith(".py"):
                continue
            if filename == "__init__.py" or filename.startswith("test_"):
                continue
            py_file = Path(dirpath) / filename

            try:
                tree = ast.parse(py_file.read_bytes())
            except Exception:
                print(f"Warning: Could not parse file '{py_file}'")
                continue

            for node in ast.walk(tree):
                if not isinstance(node, ast.ClassDef):
                    continue

                inherits_from_base = any(
                    (isinstance(base, ast.Name) and base.id in base_handler_names)
                    or (isinstance(base, ast.Attribute) and base.attr in base_handler_names)
                    for base in node.bases
                )
                if not inherits_from_base:
                    continue

                relative_path = py_file.relative_to(plugin_path)
                module_path = str(relative_path.with_suffix("")).replace("/", ".")
                class_ref = f"{plugin_path.name}.{module_path}:{node.name}"

                if not any(class_ref in ref for ref in referenced_classes):
                    unreferenced.append(class_ref)

    return unreferenced


def _find_unresolvable_handlers(
    plugin_path: Path, manifest_json: dict
) -> builtins.list[tuple[str, str]]:
    """Find manifest handler classes whose module file won't resolve at runtime.

    The plugin runner loads each handler by mapping its dotted module path to a
    file *relative to the parent of the install directory*: a plugin installed
    at ``plugins/<name>/`` loads handler ``<name>.routes.api`` from
    ``plugins/<name>/routes/api.py`` (see
    ``plugin_runner.sandbox.sandbox_from_module``). The leading module segment
    is therefore the plugin's own package (which must equal the manifest
    ``name``) and the remaining segments are a path *inside* the plugin
    directory — the same directory that holds ``CANVAS_MANIFEST.json``.

    A common mistake is leaving ``CANVAS_MANIFEST.json`` in a parent directory
    above the package (so ``<name>/routes/api.py`` actually lives at
    ``<name>/<name>/routes/api.py`` once installed). That passes schema
    validation and imports fine locally via ``sys.path``, then fails on the
    instance with ``ModuleNotFoundError``. This check mirrors the runner's
    resolution against the on-disk layout so the problem surfaces here instead.

    Returns ``(class_ref, expected_relative_path)`` for each handler that won't
    resolve, where ``expected_relative_path`` is where the runner will look,
    relative to the plugin directory.
    """
    name = manifest_json.get("name")
    components = manifest_json.get("components", {})

    # The runner loads protocols + applications + handlers; mirror that exact
    # set (see plugin_runner.import_plugin).
    class_refs = []
    for key in ("protocols", "applications", "handlers"):
        for item in components.get(key, []):
            if class_ref := item.get("class", ""):
                class_refs.append(class_ref)

    unresolvable = []
    for class_ref in class_refs:
        module_path = class_ref.split(":", 1)[0]
        segments = module_path.split(".")

        # The leading segment must be the plugin's own package and there must be
        # at least one submodule segment for the handler to live in a file
        # inside the plugin directory.
        if len(segments) < 2 or segments[0] != name:
            unresolvable.append((class_ref, f"{module_path.replace('.', '/')}.py"))
            continue

        relative = "/".join(segments[1:]) + ".py"
        if not plugin_path.joinpath(*segments[1:]).with_suffix(".py").exists():
            unresolvable.append((class_ref, relative))

    return unresolvable


def _refuse_unusable_license(plugin_dir: Path, manifest_json: dict[str, Any]) -> None:
    """Refuse a customizable plugin without a LICENSE file another organization can accept.

    The folder is listed to match the name exactly, since a case-insensitive file system
    opens ``license`` as ``LICENSE``. The manifest's ``license`` string plays no part.

    Args:
        plugin_dir (Path): The package folder holding CANVAS_MANIFEST.json.
        manifest_json (dict[str, Any]): A manifest that already passes validation.

    Returns:
        None: Raises ``ValidationError`` naming the LICENSE file when it is refused.
    """
    offers: dict[str, bool] = (manifest_json.get("catalog") or {}).get("offers") or {}
    if not offers.get("customize"):
        return

    try:
        with os.scandir(plugin_dir) as entries:
            found: os.DirEntry[str] | None = next(
                (entry for entry in entries if entry.name == "LICENSE"), None
            )
    except OSError as error:
        raise ValidationError(
            f"The plugin folder could not be listed to find the LICENSE file: {error.strerror}."
        ) from None

    if found is None:
        raise ValidationError(LICENSE_MISSING)
    if not found.is_file(follow_symlinks=False):
        raise ValidationError(
            "The LICENSE file beside CANVAS_MANIFEST.json must be a regular file, "
            "not a folder or a link."
        )

    try:
        with open(found.path, "rb") as license_file:
            content: bytes = license_file.read(LICENSE_MAX_BYTES + 1)
    except OSError as error:
        raise ValidationError(f"The LICENSE file could not be read: {error.strerror}.") from None

    if len(content) > LICENSE_MAX_BYTES:
        raise ValidationError("The LICENSE file is over 100 KB (102,400 bytes).")
    try:
        text: str = content.decode("utf-8")
    except UnicodeDecodeError:
        raise ValidationError("The LICENSE file is not UTF-8 text.") from None
    # A NUL cannot be saved with an acceptance, and UTF-16 without a byte order mark decodes as
    # UTF-8 full of them.
    if "\x00" in text:
        raise ValidationError("The LICENSE file is not UTF-8 text.")
    if not text.removeprefix("\ufeff").strip():
        raise ValidationError("The LICENSE file is blank.")


def _refuse_unpushed_license(
    plugin_dir: Path, pushed: Collection[tuple[Path, Path]] | None
) -> None:
    """Refuse a customizable plugin whose LICENSE file the deploy leaves out, as when git ignores it.

    Args:
        plugin_dir (Path): The package folder holding a CANVAS_MANIFEST.json that passes validation.
        pushed (Collection[tuple[Path, Path]] | None): Each file the deploy sends, with its path
            relative to the package, or None when that is not known yet.

    Returns:
        None: Raises ``ValidationError`` when the pushed files hold no LICENSE beside the manifest.
    """
    if pushed is None:
        return
    manifest_json: dict[str, Any] = json.loads((plugin_dir / "CANVAS_MANIFEST.json").read_text())
    offers: dict[str, bool] = (manifest_json.get("catalog") or {}).get("offers") or {}
    if offers.get("customize") and all(relative != Path("LICENSE") for _, relative in pushed):
        raise ValidationError(
            f"{LICENSE_MISSING} The deploy does not push the one in this folder, "
            "so check whether .gitignore excludes it."
        )


def validate_manifest(
    plugin_name: Path = typer.Argument(..., help="Path to plugin to validate"),
) -> None:
    """Validate the Canvas Manifest json file."""
    if not plugin_name.exists():
        raise typer.BadParameter(f"Plugin {plugin_name} does not exist")

    if not plugin_name.is_dir():
        raise typer.BadParameter(f"Plugin {plugin_name} is not a directory, nothing to validate")

    manifest = plugin_name / "CANVAS_MANIFEST.json"

    if not manifest.exists():
        raise typer.BadParameter(
            f"Plugin {plugin_name} does not have a CANVAS_MANIFEST.json file to validate"
        )

    try:
        manifest_json = json.loads(manifest.read_text())
        components = manifest_json.get("components", {})
        handler_key = "handlers" if "handlers" in components else "protocols"
        handlers = components.get(handler_key, [])
        if new_handlers := _get_handlers_with_new_cqm_properties(handlers, plugin_name):
            print(
                f"Updating the CANVAS_MANIFEST.json file for {plugin_name} with CQM meta properties"
            )
            manifest_json["components"][handler_key] = new_handlers
            manifest.write_text(json.dumps(manifest_json))
            manifest_json = json.loads(manifest.read_text())

    except json.JSONDecodeError:
        print("There was a problem loading the manifest file, please ensure it's valid JSON")
        raise typer.Abort() from None

    validate_manifest_file(manifest_json)
    _refuse_unusable_license(plugin_name, manifest_json)

    # Check that every declared handler resolves to a file where the runner
    # will look for it. This catches a misplaced CANVAS_MANIFEST.json (e.g. one
    # sitting above the package directory) that would otherwise pass validation
    # and fail to load on the instance with a ModuleNotFoundError.
    unresolvable = _find_unresolvable_handlers(plugin_name, manifest_json)
    if unresolvable:
        print(
            "\nError: these handler classes won't be found by the plugin runner "
            "with the current directory layout:"
        )
        for class_ref, expected in unresolvable:
            print(f"  - {class_ref}\n      runner expects: {plugin_name.name}/{expected}")
        print(
            "\nCANVAS_MANIFEST.json must live inside the plugin's package directory "
            '(the directory whose name matches the manifest "name"), alongside the '
            "handler packages — not in a parent directory above them.\n"
        )
        raise typer.Exit(code=1)

    # Check for unreferenced handlers
    unreferenced = _find_unreferenced_handlers(plugin_name, manifest_json)
    if unreferenced:
        print(
            "\nWarning: Found handler classes that are not referenced in the CANVAS_MANIFEST.json:"
        )
        for handler in unreferenced:
            print(f"  - {handler}")
        print("These handlers will not be loaded unless you add them to the manifest.\n")

    print(f"Plugin {plugin_name} has a valid CANVAS_MANIFEST.json file")


def _validate_plugin_loads(plugin_name: Path) -> None:
    """Sandbox-load every handler and agent declared in the manifest and report failures.

    Surfaces sandbox violations (disallowed imports, restricted syntax, import
    errors) at validation time instead of at runtime on the instance. Uses the
    same loader as the plugin runner, so a pass here means the handlers' modules
    import cleanly under the sandbox. Raises ``typer.Exit(1)`` on any failure.

    Note: this exercises module-level code only — violations that occur inside a
    handler's ``compute()`` at request time are not caught here.
    """
    plugin_path = plugin_name.resolve()
    manifest_json = json.loads((plugin_path / "CANVAS_MANIFEST.json").read_text())
    components = manifest_json.get("components", {})
    # The same component lists the runner's import_plugin loads.
    handlers = (
        components.get("protocols", [])
        + components.get("applications", [])
        + components.get("handlers", [])
        + components.get("agents", [])
    )

    if not handlers:
        return

    # Make the plugin's package importable, mirroring what the runner does when
    # it loads installed plugins from PLUGIN_DIRECTORY (see plugin_runner). This
    # lets intra-package imports and Django model registration resolve the way
    # they will on the instance.
    parent_dir = str(plugin_path.parent)
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)

    print(f"Loading {len(handlers)} handler(s) and agent(s) in the sandbox:")

    with collect_missing_attribute_reads() as missing:
        results = sandbox_plugin_handlers(plugin_path.name, plugin_path, handlers)

    agent_entries = [id(entry) for entry in components.get("agents", [])]
    failures = []
    for r in results:
        label = r.handler.get("class", "<unknown>")
        problems = []
        if r.error is None and id(r.handler) in agent_entries and r.scope and r.handler_class:
            # The run fails on a grant the runner cannot apply; say so before deploy.
            registry = getattr(r.scope[r.handler_class], "tools", None) or ToolRegistry()
            problems = grant_problems(registry, r.handler.get("tools") or {})
        if r.error is not None:
            failures.append(r)
            print(f"  ✗ {label}")
            print(f"      {type(r.error).__name__}: {r.error}")
        elif problems:
            failures.append(r)
            print(f"  ✗ {label}")
            for problem in problems:
                print(f"      {problem}")
        else:
            print(f"  ✓ {label}")

    if missing:
        print(
            "\nWarning: these names do not exist. Each reads as None today and will raise an "
            "AttributeError in a future release:"
        )
        for name in missing:
            print(f"  - {name}")

    if failures:
        print(f"\n{len(failures)} of {len(results)} component(s) failed to load in the sandbox.")
        raise typer.Exit(1)

    print(f"All {len(results)} component(s) load cleanly in the sandbox.")


def _lint_plugin_static(
    plugin_name: Path, files: Iterable[tuple[Path, Path]] | None = None
) -> None:
    """Static pre-load lint (:func:`lint_plugin`): sandbox constructs, request handling,
    API routes that admit every caller, shipped credentials and Custom Data setup. Prints
    warnings and raises ``typer.Exit(1)`` on any error-severity finding.
    """
    manifest_path = plugin_name / "CANVAS_MANIFEST.json"
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, json.JSONDecodeError):
        manifest = {}

    findings = lint_plugin(plugin_name, manifest, files)
    if not findings:
        return

    warnings = [f for f in findings if f.severity == "warning"]
    errors = [f for f in findings if f.severity == "error"]

    for w in warnings:
        print(f"  ⚠ {w.location}  [{w.code}]  {w.message}")

    if errors:
        print("\nThese issues must be fixed before the plugin can be installed:")
        for e in errors:
            print(f"  ✗ {e.location}  [{e.code}]  {e.message}")
        raise typer.Exit(code=1)


def validate(
    plugin_name: Path = typer.Argument(..., help="Path to plugin to validate"),
) -> None:
    """Validate a plugin's manifest and that all its handlers and agents load in the sandbox."""
    validate_manifest(plugin_name)
    _lint_plugin_static(plugin_name)
    _validate_plugin_loads(plugin_name)


def check_unpushed_history(versions: Iterable[tuple[Path, str]]) -> None:
    """Print the credential findings in file versions that earlier unpushed commits hold, and
    raise ``typer.Exit(1)`` on an error, since the push sends those commits too.
    """
    findings = plugin_lint.credential_findings(versions)
    if not findings:
        return
    print("Earlier commits this deploy pushes hold these, though the current files do not:")
    for w in (f for f in findings if f.severity == "warning"):
        print(f"  ⚠ {w.location}  [{w.code}]  {w.message}")
    errors = [f for f in findings if f.severity == "error"]
    if errors:
        print(
            "\nThese must be removed before the plugin can be deployed. Rewrite the commits "
            "that add them, which are not pushed yet, and rotate each credential:"
        )
        for e in errors:
            print(f"  ✗ {e.location}  [{e.code}]  {e.message}")
        raise typer.Exit(code=1)


def lint_pushed(plugin_dir: Path, pushed: Collection[tuple[Path, Path]] | None) -> None:
    """The checks that read ``pushed``, the files a deploy sends: the LICENSE rule and the static lint."""
    _refuse_unpushed_license(plugin_dir, pushed)
    _lint_plugin_static(plugin_dir, pushed)


def validate_pushed(plugin_dir: Path, pushed: Collection[tuple[Path, Path]] | None) -> None:
    """`validate`, with the credential and LICENSE rules reading ``pushed``, the files a deploy
    sends.
    """
    validate_manifest(plugin_dir)
    lint_pushed(plugin_dir, pushed)
    _validate_plugin_loads(plugin_dir)


def update(
    name: str = typer.Argument(..., help="Plugin name to update"),
    package_path: Path | None = typer.Option(
        help="Path to a wheel or sdist file containing the python package to install",
        default=None,
    ),
    is_enabled: bool | None = typer.Option(
        None, "--enable/--disable", show_default=False, help="Enable/disable the plugin"
    ),
    secrets: builtins.list[str] = typer.Option(
        [], "--secret", callback=parse_secrets, help="Secrets to set, e.g. Key=value"
    ),
    host: str | None = typer.Option(
        callback=get_default_host,
        help="Canvas instance to connect to",
        default=None,
    ),
) -> None:
    """Updates a plugin from an instance."""
    if not host:
        raise typer.BadParameter("Please specify a host or set a default via the `auth` command")

    if package_path:
        validate_package(package_path)

    token = get_or_request_api_token(host)

    encoded_secrets = []
    for pair in secrets:
        encoded = base64.b64encode(pair.encode()).decode()
        encoded_secrets.append(("secret", encoded))

    args = [
        *((f"is_enabled={is_enabled}",) if is_enabled is not None else ()),
        *((f"package_path={package_path}",) if package_path is not None else ()),
        *((f"secrets={','.join([s.split('=')[0] for s in secrets])}",) if secrets else ()),
    ]

    print(f"Updating plugin {name} from {host}" + (f" with {', '.join(args)}" if args else ""))

    url = plugin_url(host, name)

    try:
        data = (
            [("is_enabled", is_enabled)] + encoded_secrets
            if is_enabled is not None
            else encoded_secrets
        )
        headers = {"Authorization": f"Bearer {token}"}

        if package_path:
            with open(package_path, "rb") as package:
                r = requests.patch(
                    url,
                    data=data,
                    headers=headers,
                    files={"package": package},
                )
        else:
            r = requests.patch(
                url,
                data=data,
                headers=headers,
            )
    except requests.exceptions.RequestException:
        print(f"Failed to connect to {host}")
        raise typer.Exit(1) from None

    if r.status_code == requests.codes.ok:
        if package_path:
            print("New plugin version uploaded! Check logs for more details.")
        elif secrets:
            print("Plugin secrets successfully updated.")

    else:
        _print_failure(r)
        raise typer.Exit(1)
