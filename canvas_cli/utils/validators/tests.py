from typing import Any

import jsonschema
import pytest
from jsonschema import ValidationError

from canvas_cli.utils.validators import validate_manifest_file
from canvas_sdk.agents.run_record import DEFAULT_RUN_SECONDS, MAX_RUN_SECONDS


@pytest.fixture
def handler_manifest_example() -> dict:
    """Return a valid handler manifest example."""
    return {
        "sdk_version": "0.3.1",
        "plugin_version": "1.0.1",
        "name": "Prompt to prescribe when assessing condition",
        "description": "To assist in ....",
        "components": {
            "handlers": [
                {
                    "class": "prompt_to_prescribe.handlers.prompt_when_assessing.PromptWhenAssessing",
                    "description": "probably the same as the plugin's description",
                    "data_access": {
                        "event": "",
                        "read": ["conditions"],
                        "write": ["commands"],
                    },
                }
            ]
        },
        "tags": {"patient_sourcing_and_intake": ["symptom_triage"]},
        "references": [],
        "license": "",
        "diagram": False,
        "readme": "README.MD",
    }


def _make_application_manifest(scope: str) -> dict:
    """Return a valid manifest with a single application using the given scope."""
    return {
        "sdk_version": "0.1.4",
        "plugin_version": "0.0.1",
        "name": "test_plugin",
        "description": "A test plugin",
        "components": {
            "applications": [
                {
                    "class": "test_plugin.apps.my_app:MyApp",
                    "name": "My App",
                    "description": "A test application",
                    "scope": scope,
                    "icon": "assets/icon.png",
                }
            ]
        },
        "tags": {},
        "license": "",
        "readme": "README.md",
    }


def test_manifest_file_schema(handler_manifest_example: dict) -> None:
    """Test that no exception raised when a valid manifest file is validated."""
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(
    "scope",
    [
        "provider_companion",
        "provider_companion_global",
        "provider_companion_patient_specific",
        "provider_companion_note_specific",
        "patient_specific",
        "global",
        "provider_menu_item",
        "portal_menu_item",
        "full_chart",
    ],
    ids=lambda s: s,
)
def test_manifest_validates_application_scope(scope: str) -> None:
    """Test that all supported application scopes pass manifest validation."""
    validate_manifest_file(_make_application_manifest(scope))


def test_manifest_rejects_invalid_application_scope() -> None:
    """Test that an unrecognized application scope fails manifest validation."""
    with pytest.raises(ValidationError, match="is not one of"):
        validate_manifest_file(_make_application_manifest("not_a_real_scope"))


def test_manifest_with_variables(handler_manifest_example: dict) -> None:
    """Test that variables array with name and sensitive fields validates."""
    handler_manifest_example["variables"] = [
        {"name": "OPENAI_API_KEY", "sensitive": True},
        {"name": "WEBHOOK_URL", "sensitive": False},
        {"name": "PLAIN_VAR"},
    ]
    validate_manifest_file(handler_manifest_example)


def test_manifest_with_legacy_secrets(
    handler_manifest_example: dict, capsys: pytest.CaptureFixture
) -> None:
    """Test that legacy secrets array still validates with a deprecation warning."""
    handler_manifest_example["secrets"] = ["MY_SECRET"]
    validate_manifest_file(handler_manifest_example)
    captured = capsys.readouterr()
    assert "deprecated" in captured.out.lower()


def test_manifest_with_empty_variables(handler_manifest_example: dict) -> None:
    """Test that an empty variables array validates."""
    handler_manifest_example["variables"] = []
    validate_manifest_file(handler_manifest_example)


def test_manifest_variable_with_default(handler_manifest_example: dict) -> None:
    """Test that non-sensitive variables can have a default value."""
    handler_manifest_example["variables"] = [
        {"name": "WEBHOOK_URL", "default": "https://example.com/webhook"},
        {"name": "RETRY_COUNT", "sensitive": False, "default": "3"},
    ]
    validate_manifest_file(handler_manifest_example)


def test_manifest_sensitive_variable_rejects_default(handler_manifest_example: dict) -> None:
    """Test that sensitive variables cannot have a default value."""
    handler_manifest_example["variables"] = [
        {"name": "API_KEY", "sensitive": True, "default": "secret123"},
    ]
    with pytest.raises(jsonschema.ValidationError):
        validate_manifest_file(handler_manifest_example)


def test_manifest_variable_rejects_extra_fields(handler_manifest_example: dict) -> None:
    """Test that variables with unknown fields are rejected."""
    handler_manifest_example["variables"] = [
        {"name": "KEY", "sensitive": True, "extra": "bad"},
    ]
    with pytest.raises(jsonschema.ValidationError):
        validate_manifest_file(handler_manifest_example)


def test_manifest_accepts_an_ordinary_application() -> None:
    """The application entry carries identity and an icon, and nothing about layout."""
    validate_manifest_file(_make_application_manifest("patient_specific"))


@pytest.mark.parametrize("name", ["intake", "acme__intake"])
def test_manifest_name_needs_no_publisher_prefix(name: str) -> None:
    """The schema accepts a name with or without a publisher prefix."""
    validate_manifest_file(_make_application_manifest("global") | {"name": name})


def test_manifest_accepts_a_publisher() -> None:
    """A manifest may name the Canvas Platform organization that publishes it."""
    validate_manifest_file(_make_application_manifest("global") | {"publisher": "acme"})


def test_manifest_publisher_is_optional() -> None:
    """A manifest without a publisher validates."""
    assert "publisher" not in _make_application_manifest("global")
    validate_manifest_file(_make_application_manifest("global"))


def test_manifest_rejects_a_publisher_that_is_not_a_string() -> None:
    """The publisher is a slug, so a number is refused."""
    with pytest.raises(jsonschema.ValidationError):
        validate_manifest_file(_make_application_manifest("global") | {"publisher": 3})


LISTING: dict[str, Any] = {
    "title": "Scribe",
    "kind": "agent",
    "category": "Charting",
    "surfaces": ["Note", "Command"],
    "keywords": ["ambient", "llm"],
    "screenshots": [{"path": "shots/chart.png", "caption": "In the chart", "alt": "A note"}],
    "agent": {
        "does": "Drafts commands.",
        "does_not": "Does not commit a draft.",
        "runs_when": "Note",
        "models": ["claude-sonnet-5"],
    },
    "token_based_pricing": True,
    "token_markup_bps": 1500,
    "pricing": [{"unit": "visit", "price_per_unit": "5.75"}],
    "vendors": [
        {"name": "Twilio", "relationship": "self_managed", "additional_fees": True},
    ],
    "setup_instructions": "setup_instructions.md",
    "setup_guide": "setup_guide.md",
    "icon": "assets/icon.png",
    "video": {"library": "chart-chat", "caption": "Drafting a note"},
    "release_notes": {"kind": "fix", "title": "Cache transcripts", "body": "Cheaper."},
}

# The same cases, under the same ids, are in canvas-medical/platform's
# `plugins/tests/test_manifest.py`, which checks the copy of these rules Platform
# enforces when a plugin is pushed. Change both together: a listing `canvas validate`
# accepts and a push refuses, or the other way round, is a plugin nobody can publish.
MINIMAL: dict[str, Any] = {
    "title": "Claims",
    "category": "Billing & RCM",
    "surfaces": ["Background"],
}
AGENT: dict[str, Any] = LISTING["agent"]
VIDEO: dict[str, Any] = {"library": "chart-chat"}
REPORT: dict[str, Any] = {"unit": "report", "price_per_unit": "0.50"}
AGENT_LISTING: dict[str, Any] = {**MINIMAL, "kind": "agent", "agent": AGENT}
TOKEN_PRICED: dict[str, Any] = {
    **AGENT_LISTING,
    "token_based_pricing": True,
    "token_markup_bps": 1500,
}
TOKENS_INCLUDED: dict[str, Any] = {
    **AGENT_LISTING,
    "token_based_pricing": False,
    "pricing": [REPORT],
}

ACCEPTED = {
    "full": LISTING,
    "minimal": MINIMAL,
    "no-keywords": {**MINIMAL, "keywords": []},
    "sub-cent-price": {**MINIMAL, "pricing": [{"unit": "page", "price_per_unit": "0.0025"}]},
    "free-unit": {**MINIMAL, "pricing": [{"unit": "visit", "price_per_unit": "0"}]},
    "agent-token-priced": TOKEN_PRICED,
    "agent-token-priced-zero-markup": {**TOKEN_PRICED, "token_markup_bps": 0},
    "agent-token-priced-with-units": {**TOKEN_PRICED, "pricing": [REPORT]},
    "agent-tokens-included": TOKENS_INCLUDED,
    "canvas-managed-vendor": {
        **MINIMAL,
        "vendors": [{"name": "Nabla", "relationship": "canvas_managed", "additional_fees": False}],
    },
    "video-without-caption": {**MINIMAL, "video": VIDEO},
    "video-library": {**MINIMAL, "video": {**VIDEO, "caption": "Drafting a note"}},
    "video-library-one-word": {**MINIMAL, "video": {"library": "intro"}},
    "maintainer-publisher": {**MINIMAL, "maintainer": "publisher"},
    "maintainer-installer": {**MINIMAL, "maintainer": "installer"},
}

VISIT = {"unit": "visit", "price_per_unit": "5.75"}
VENDOR = {"name": "Twilio", "relationship": "self_managed", "additional_fees": True}

REFUSED = {
    "unknown-field": {**MINIMAL, "tagline": "x"},
    "missing-title": {"category": "Charting", "surfaces": ["Note"]},
    "blank-title": {**MINIMAL, "title": "   "},
    "long-title": {**MINIMAL, "title": "x" * 65},
    "missing-category": {"title": "No category", "surfaces": ["Note"]},
    "unknown-category": {**MINIMAL, "category": "Fun"},
    "no-surfaces": {**MINIMAL, "surfaces": []},
    "repeated-surface": {**MINIMAL, "surfaces": ["Note", "Note"]},
    "bad-keyword": {**MINIMAL, "keywords": ["Not OK"]},
    "agent-without-boundary": {**MINIMAL, "kind": "agent"},
    "plugin-with-boundary": {**MINIMAL, "agent": AGENT},
    "agent-extra-field": {**MINIMAL, "kind": "agent", "agent": {**AGENT, "budget": 3}},
    "screenshot-escapes": {**MINIMAL, "screenshots": [{"path": "../x.png", "alt": "a"}]},
    "double-dot-in-a-name": {**MINIMAL, "screenshots": [{"path": "shots/a..b.png", "alt": "a"}]},
    "screenshot-absolute": {**MINIMAL, "screenshots": [{"path": "/x.png", "alt": "a"}]},
    "screenshot-gif": {**MINIMAL, "screenshots": [{"path": "x.gif", "alt": "a"}]},
    "screenshot-uppercase": {**MINIMAL, "screenshots": [{"path": "x.PNG", "alt": "a"}]},
    "screenshot-no-alt": {**MINIMAL, "screenshots": [{"path": "x.png"}]},
    "screenshot-extra-field": {
        **MINIMAL,
        "screenshots": [{"path": "x.png", "alt": "a", "width": 3}],
    },
    "unknown-release-kind": {**MINIMAL, "release_notes": {"kind": "feature", "title": "t"}},
    "release-extra-field": {
        **MINIMAL,
        "release_notes": {"kind": "fix", "title": "t", "author": "me"},
    },
    "null-release-notes": {**MINIMAL, "release_notes": None},
    "setup-outside-package": {**MINIMAL, "setup_instructions": "/etc/passwd"},
    "setup-escapes": {**MINIMAL, "setup_instructions": "../setup.md"},
    "setup-guide-outside-package": {**MINIMAL, "setup_guide": "/etc/passwd"},
    "setup-guide-escapes": {**MINIMAL, "setup_guide": "../guide.md"},
    "null-setup-guide": {**MINIMAL, "setup_guide": None},
    "icon-escapes": {**MINIMAL, "icon": "../icon.png"},
    "icon-not-an-image": {**MINIMAL, "icon": "icon.svg"},
    "icon-uppercase": {**MINIMAL, "icon": "icon.PNG"},
    "null-icon": {**MINIMAL, "icon": None},
    "null-video": {**MINIMAL, "video": None},
    "video-no-library": {**MINIMAL, "video": {"caption": "Drafting a note"}},
    "video-youtube-url": {**MINIMAL, "video": {"url": "https://youtu.be/dQw4w9WgXcQ"}},
    "video-sha256": {**MINIMAL, "video": {"sha256": "ab" * 32}},
    "video-poster": {**MINIMAL, "video": {**VIDEO, "poster": "assets/poster.png"}},
    "video-extra-field": {**MINIMAL, "video": {**VIDEO, "autoplay": True}},
    "video-library-uppercase": {**MINIMAL, "video": {"library": "Chart-Chat"}},
    "video-library-path": {**MINIMAL, "video": {"library": "chart-chat/video.mp4"}},
    "video-library-url": {
        **MINIMAL,
        "video": {"library": "https://videos.canvasmedical.com/chart-chat/video.mp4"},
    },
    "video-library-double-hyphen": {**MINIMAL, "video": {"library": "chart--chat"}},
    "video-library-trailing-hyphen": {**MINIMAL, "video": {"library": "chart-chat-"}},
    "video-library-trailing-newline": {**MINIMAL, "video": {"library": "chart-chat\n"}},
    "video-library-too-long": {**MINIMAL, "video": {"library": "a" * 65}},
    "video-library-number": {**MINIMAL, "video": {"library": 42}},
    "unknown-maintainer": {**MINIMAL, "maintainer": "canvas"},
    "null-maintainer": {**MINIMAL, "maintainer": None},
    "video-long-caption": {**MINIMAL, "video": {**VIDEO, "caption": "x" * 41}},
    "video-list": {**MINIMAL, "video": [VIDEO]},
    "integration-block": {**MINIMAL, "integration": {"unit": "visits"}},
    "empty-pricing": {**MINIMAL, "pricing": []},
    "null-pricing": {**MINIMAL, "pricing": None},
    "pricing-number": {**MINIMAL, "pricing": [{"unit": "visit", "price_per_unit": 5.75}]},
    "pricing-five-places": {**MINIMAL, "pricing": [{"unit": "visit", "price_per_unit": "0.00001"}]},
    "pricing-negative": {**MINIMAL, "pricing": [{"unit": "visit", "price_per_unit": "-1"}]},
    "pricing-no-price": {**MINIMAL, "pricing": [{"unit": "visit"}]},
    "pricing-no-unit": {**MINIMAL, "pricing": [{"price_per_unit": "1"}]},
    "pricing-long-unit": {**MINIMAL, "pricing": [{"unit": "x" * 41, "price_per_unit": "1"}]},
    "pricing-extra-field": {**MINIMAL, "pricing": [{**VISIT, "currency": "USD"}]},
    "pricing-repeated-unit": {**MINIMAL, "pricing": [VISIT, {**VISIT, "unit": "Visit"}]},
    "pricing-too-many": {
        **MINIMAL,
        "pricing": [{"unit": f"unit {n}", "price_per_unit": "1"} for n in range(11)],
    },
    "token-line": {**MINIMAL, "pricing": [{"unit": "token", "markup_bps": 1500}]},
    "token-unit-with-price": {
        **MINIMAL,
        "pricing": [{"unit": " Tokens ", "price_per_unit": "0.01"}],
    },
    "markup-on-unit": {**MINIMAL, "pricing": [{**VISIT, "markup_bps": 1500}]},
    "agent-without-token-pricing": AGENT_LISTING,
    "plugin-with-token-pricing": {**MINIMAL, "token_based_pricing": False},
    "plugin-with-markup": {**MINIMAL, "token_markup_bps": 1500},
    "token-priced-without-markup": {**AGENT_LISTING, "token_based_pricing": True},
    "tokens-included-with-markup": {**TOKENS_INCLUDED, "token_markup_bps": 1500},
    "tokens-included-without-pricing": {**AGENT_LISTING, "token_based_pricing": False},
    "token-pricing-not-boolean": {**TOKEN_PRICED, "token_based_pricing": "yes"},
    "markup-too-high": {**TOKEN_PRICED, "token_markup_bps": 10_001},
    "markup-negative": {**TOKEN_PRICED, "token_markup_bps": -1},
    "markup-string": {**TOKEN_PRICED, "token_markup_bps": "1500"},
    "markup-boolean": {**TOKEN_PRICED, "token_markup_bps": True},
    "markup-null": {**TOKEN_PRICED, "token_markup_bps": None},
    "markup-float": {**TOKEN_PRICED, "token_markup_bps": 1500.0},
    "empty-vendors": {**MINIMAL, "vendors": []},
    "null-vendors": {**MINIMAL, "vendors": None},
    "vendor-unknown-relationship": {**MINIMAL, "vendors": [{**VENDOR, "relationship": "partner"}]},
    "vendor-fees-not-boolean": {**MINIMAL, "vendors": [{**VENDOR, "additional_fees": "yes"}]},
    "vendor-no-fees": {
        **MINIMAL,
        "vendors": [{"name": "Twilio", "relationship": "self_managed"}],
    },
    "vendor-no-name": {
        **MINIMAL,
        "vendors": [{"relationship": "self_managed", "additional_fees": False}],
    },
    "vendor-long-name": {**MINIMAL, "vendors": [{**VENDOR, "name": "x" * 65}]},
    "vendor-extra-field": {**MINIMAL, "vendors": [{**VENDOR, "url": "https://twilio.com"}]},
    "vendor-repeated": {**MINIMAL, "vendors": [VENDOR, {**VENDOR, "name": "twilio"}]},
    "vendors-too-many": {
        **MINIMAL,
        "vendors": [{**VENDOR, "name": f"Vendor {n}"} for n in range(11)],
    },
}


@pytest.mark.parametrize("catalog", ACCEPTED.values(), ids=ACCEPTED.keys())
def test_manifest_accepts_catalog_listing(handler_manifest_example: dict, catalog: dict) -> None:
    """Test that a well-formed catalog listing validates."""
    handler_manifest_example["catalog"] = catalog
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize("catalog", REFUSED.values(), ids=REFUSED.keys())
def test_manifest_rejects_malformed_catalog_listing(
    handler_manifest_example: dict, catalog: dict
) -> None:
    """Test that a malformed catalog listing fails manifest validation."""
    handler_manifest_example["catalog"] = catalog
    with pytest.raises(ValidationError):
        validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(
    "line", [{"unit": "token", "markup_bps": 1500}, {"unit": " Tokens ", "price_per_unit": "0.01"}]
)
def test_manifest_refuses_a_token_pricing_line_with_a_sentence_naming_the_flags(
    handler_manifest_example: dict, line: dict
) -> None:
    """A `token` pricing line gets a sentence naming token_based_pricing and token_markup_bps."""
    handler_manifest_example["catalog"] = {**MINIMAL, "pricing": [line]}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert "token_based_pricing" in error.value.message
    assert "token_markup_bps" in error.value.message


@pytest.mark.parametrize(
    "video",
    [
        {"url": "https://youtu.be/dQw4w9WgXcQ"},
        {"sha256": "ab" * 32},
        {"library": "chart-chat", "poster": "assets/poster.png"},
    ],
    ids=["video-youtube-url", "video-sha256", "video-poster"],
)
def test_manifest_refuses_a_retired_video_shape_with_platforms_sentence(
    handler_manifest_example: dict, video: dict
) -> None:
    """A video naming `url`, `sha256` or `poster` gets the sentence Canvas Platform gives."""
    handler_manifest_example["catalog"] = {**MINIMAL, "video": video}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert error.value.message == (
        "catalog video is named by its slug in the Canvas video library, as "
        '{"library": "chart-chat"}, and the library holds its poster.'
    )


def _dependency(name: str = "scribe_core", **overrides: Any) -> dict:
    """Return a valid dependency entry, with any key overridden."""
    return {"name": name, "publisher": "canvas-medical", "version": "1.16.0", **overrides}


def _without(entry: dict, key: str) -> dict:
    """Return ``entry`` without ``key``."""
    return {k: v for k, v in entry.items() if k != key}


def _bundle_manifest(**overrides: Any) -> dict:
    """Return a valid bundle manifest, with any top-level key overridden."""
    return {
        "sdk_version": "0.260.0",
        "plugin_version": "2.0.0",
        "name": "scribe",
        "description": "A bundle of plugins deployed together.",
        "bundle": True,
        "dependencies": [
            _dependency(),
            _dependency("commands_kit", version="0.1.1"),
            _dependency("scribe_admin", publisher="acme", version="1.4.0rc1"),
        ],
        "tags": {},
        "license": "",
        "readme": "README.md",
        **overrides,
    }


def test_manifest_accepts_bundle() -> None:
    """A bundle naming each dependency by name, publisher and exact version validates."""
    validate_manifest_file(_bundle_manifest())


def test_manifest_accepts_dependencies_on_a_plugin_with_code(
    handler_manifest_example: dict,
) -> None:
    """A plugin that is not a bundle may still declare dependencies."""
    handler_manifest_example["dependencies"] = [_dependency("commands_kit")]
    validate_manifest_file(handler_manifest_example)


def test_manifest_accepts_one_name_from_two_publishers() -> None:
    """Two publishers' plugins of the same name are two dependencies."""
    validate_manifest_file(
        _bundle_manifest(dependencies=[_dependency(), _dependency(publisher="acme")])
    )


def test_manifest_requires_components_unless_bundle(handler_manifest_example: dict) -> None:
    """A plugin that is not a bundle still needs components."""
    del handler_manifest_example["components"]
    with pytest.raises(ValidationError):
        validate_manifest_file(handler_manifest_example)


def test_manifest_names_the_code_keys_a_bundle_carries() -> None:
    """A bundle carrying code keys is refused with a message naming them."""
    manifest = _bundle_manifest(
        variables=[{"name": "API_KEY"}], custom_data={"namespace": "a__b", "access": "read"}
    )
    with pytest.raises(ValidationError, match="cannot declare custom_data, variables"):
        validate_manifest_file(manifest)


@pytest.mark.parametrize("version", ["~=1.16", "~=0.1.1", "~=1.16.0", "~=2.0rc1"])
def test_manifest_accepts_a_compatible_release_pin(version: str) -> None:
    """A `~=` pin with at least two release components is accepted alongside exact versions."""
    validate_manifest_file(_bundle_manifest(dependencies=[_dependency(version=version)]))


@pytest.mark.parametrize(
    "version",
    [
        ">=1.16",
        "<2",
        "==1.16.0",
        "!=1.16.0",
        "===1.16.0",
        ">=1,<2",
        "~=1.16,<1.18",
        "1.*",
        "==1.*",
        "~=1",
        "~=1.*",
        "~= 1.16",
        "latest",
    ],
)
def test_manifest_refuses_any_other_version_specifier_with_a_clear_sentence(version: str) -> None:
    """Anything but an exact version or a `~=X.Y` pin is refused with a sentence naming both
    accepted forms and what `~=` allows.
    """
    manifest = _bundle_manifest(dependencies=[_dependency(version=version)])
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(manifest)
    assert error.value.message == (
        f"dependency 'scribe_core': {version!r} is not a version a dependency accepts. "
        "Name one exact version, such as '1.16.0', or a compatible release, such as "
        "'~=1.16' (1.16 or later, below 2.0) or '~=0.1.1' (0.1.1 or later, below 0.2)."
    )


BUNDLE_REFUSED: dict[str, dict] = {
    "no-dependencies": _bundle_manifest(dependencies=[]),
    "dependencies-missing": _without(_bundle_manifest(), "dependencies"),
    "components": _bundle_manifest(
        components={"handlers": [{"class": "scribe.handlers:Handler", "description": "x"}]}
    ),
    "custom-data": _bundle_manifest(custom_data={"namespace": "a__b", "access": "read"}),
    "variables": _bundle_manifest(variables=[{"name": "API_KEY"}]),
    "secrets": _bundle_manifest(secrets=["API_KEY"]),
    "dependency-without-publisher": _bundle_manifest(
        dependencies=[_without(_dependency(), "publisher")]
    ),
    "dependency-empty-publisher": _bundle_manifest(dependencies=[_dependency(publisher="")]),
    "dependency-without-version": _bundle_manifest(
        dependencies=[_without(_dependency(), "version")]
    ),
    "dependency-bad-name": _bundle_manifest(dependencies=[_dependency("Scribe-Core")]),
    "dependency-range": _bundle_manifest(dependencies=[_dependency(version=">=1,<2")]),
    "dependency-compatible-release-one-component": _bundle_manifest(
        dependencies=[_dependency(version="~=1")]
    ),
    "dependency-bad-version": _bundle_manifest(dependencies=[_dependency(version="latest")]),
    "dependency-source": _bundle_manifest(
        dependencies=[_dependency(source={"git": "https://github.com/canvas-medical/scribe"})]
    ),
    "dependency-repeated": _bundle_manifest(
        dependencies=[_dependency(), _dependency(version="1.17.0")]
    ),
    "dependency-on-itself": _bundle_manifest(dependencies=[_dependency("scribe")]),
}


@pytest.mark.parametrize("manifest", BUNDLE_REFUSED.values(), ids=BUNDLE_REFUSED.keys())
def test_manifest_rejects_malformed_bundle(manifest: dict) -> None:
    """A bundle that carries code, or whose dependencies are malformed, fails validation."""
    with pytest.raises(ValidationError):
        validate_manifest_file(manifest)


def test_manifest_accepts_a_dependency_name_of_256_characters() -> None:
    """Plugin names run up to 256 characters on instances, so a dependency can name one."""
    validate_manifest_file(_bundle_manifest(dependencies=[_dependency("c" * 256)]))


@pytest.mark.parametrize("name", ["c" * 257, "Scribe-Core"], ids=["too-long", "bad-name"])
def test_manifest_refuses_a_dependency_name_outside_the_plugin_name_rule(name: str) -> None:
    """A dependency name follows the plugin name rule, refused with the sentence Canvas
    Platform gives (its `test_manifest.py` holds the same 257-character case).
    """
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(_bundle_manifest(dependencies=[_dependency(name)]))
    assert "at most 256" in error.value.message
    assert "lowercase letters, digits and underscores" in error.value.message


@pytest.mark.parametrize(
    ("version", "normalized"),
    [("v1.16.0", "1.16.0"), (" 1.16.0", "1.16.0"), ("1.16.0 ", "1.16.0"), ("V2", "2")],
)
def test_manifest_refuses_an_exact_version_not_written_in_normal_form(
    version: str, normalized: str
) -> None:
    """An exact version PEP 440 parses but writes differently is refused, naming its normal form."""
    manifest = _bundle_manifest(dependencies=[_dependency(version=version)])
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(manifest)
    assert f"write it as {normalized!r}" in error.value.message


def test_manifest_accepts_a_dependency_sharing_its_name_from_another_publisher() -> None:
    """A plugin of the same name from a different publisher is another plugin, not itself."""
    validate_manifest_file(_bundle_manifest(publisher="acme", dependencies=[_dependency("scribe")]))


@pytest.mark.parametrize("publisher", [None, "canvas-medical"])
def test_manifest_refuses_a_dependency_on_itself(publisher: str | None) -> None:
    """A dependency of the plugin's own name is itself unless another publisher is named."""
    overrides: dict[str, Any] = {"dependencies": [_dependency("scribe")]}
    if publisher:
        overrides["publisher"] = publisher
    with pytest.raises(ValidationError, match="is the plugin itself"):
        validate_manifest_file(_bundle_manifest(**overrides))


def _agent_manifest(tools: dict) -> dict:
    """Return a valid manifest with one agent carrying the given tool grant."""
    return {
        "sdk_version": "0.3.1",
        "plugin_version": "1.0.1",
        "name": "agent plugin",
        "description": "An agent",
        "components": {
            "agents": [
                {"class": "my_plugin.agents.chat:ChatAgent", "description": "chat", "tools": tools}
            ]
        },
        "tags": {},
        "references": [],
        "license": "",
        "diagram": False,
        "readme": "README.MD",
    }


def test_manifest_accepts_tools_that_need_approval() -> None:
    """An agent's grant can list tools whose changes the requester approves."""
    validate_manifest_file(
        _agent_manifest({"allowed": ["@task_writes"], "approve": ["@task_writes"]})
    )


def test_manifest_rejects_an_unknown_tools_key() -> None:
    """A misspelled key is refused rather than ignored."""
    with pytest.raises(ValidationError):
        validate_manifest_file(_agent_manifest({"allowed": [], "aprove": ["create_task"]}))


def _with_run_seconds(run_seconds: object) -> dict:
    manifest = _agent_manifest({"allowed": []})
    manifest["components"]["agents"][0]["run_seconds"] = run_seconds
    return manifest


def test_manifest_accepts_run_seconds_up_to_the_ceiling() -> None:
    """An agent may ask for more time per run, up to the platform's ceiling."""
    validate_manifest_file(_with_run_seconds(MAX_RUN_SECONDS))


def test_manifest_accepts_run_seconds_at_the_default() -> None:
    """The default is the least an agent may ask for."""
    validate_manifest_file(_with_run_seconds(DEFAULT_RUN_SECONDS))


@pytest.mark.parametrize(
    "run_seconds", [MAX_RUN_SECONDS + 1, DEFAULT_RUN_SECONDS - 1, 20, 0, "900"]
)
def test_manifest_rejects_run_seconds_outside_the_ceiling(run_seconds: object) -> None:
    """More than the ceiling, less than the default (which leaves no model time past the
    deadline margin), or a string fails validation.
    """
    with pytest.raises(ValidationError):
        validate_manifest_file(_with_run_seconds(run_seconds))


@pytest.mark.parametrize("level", ["status", "activity", "reply"])
def test_manifest_accepts_a_progress_level(level: str) -> None:
    """An agent may declare how much of a run's progress its user sees."""
    manifest = _agent_manifest({"allowed": []})
    manifest["components"]["agents"][0]["progress"] = level
    validate_manifest_file(manifest)


@pytest.mark.parametrize("level", ["everything", "replies", 1])
def test_manifest_rejects_an_unknown_progress_level(level: object) -> None:
    """Only the levels the platform streams can be declared."""
    manifest = _agent_manifest({"allowed": []})
    manifest["components"]["agents"][0]["progress"] = level
    with pytest.raises(ValidationError):
        validate_manifest_file(manifest)


# Canvas Platform checks a copy of these rules when a plugin is pushed, against the same
# cases under the same ids. Change both together: a manifest `canvas validate` accepts
# and a push refuses, or the other way round, is a plugin nobody can publish.
STUDIO_ACCEPTED: dict[str, Any] = {
    "studio_configure_and_install": {
        "eligible": {"configure_and_install": True, "build": True},
        "current": "configure_and_install",
    },
    "studio_build": {
        "eligible": {"configure_and_install": True, "build": True},
        "current": "build",
    },
    "studio_build_only": {
        "eligible": {"configure_and_install": False, "build": True},
        "current": "build",
    },
}
STUDIO_ELIGIBLE: dict[str, Any] = {"configure_and_install": True, "build": True}
STUDIO_REFUSED: dict[str, tuple[Any, str]] = {
    "studio_unknown_type": (
        {"eligible": STUDIO_ELIGIBLE, "current": "deploy"},
        "'deploy' is not one of ['configure_and_install', 'build']",
    ),
    "studio_current_not_eligible": (
        {"eligible": {"configure_and_install": True, "build": False}, "current": "build"},
        "studio.current names build, which studio.eligible.build sets false.",
    ),
    "studio_eligible_unknown_key": (
        {"eligible": {**STUDIO_ELIGIBLE, "publish": True}, "current": "build"},
        "'publish' was unexpected",
    ),
    "studio_eligible_not_bool": (
        {"eligible": {"configure_and_install": True, "build": 1}, "current": "build"},
        "1 is not of type 'boolean'",
    ),
    "studio_missing_current": ({"eligible": STUDIO_ELIGIBLE}, "'current' is a required property"),
    "studio_missing_eligible": ({"current": "build"}, "'eligible' is a required property"),
    "studio_unknown_key": (
        {"eligible": STUDIO_ELIGIBLE, "current": "build", "owner": "x"},
        "'owner' was unexpected",
    ),
    "studio_not_object": ("build", "'build' is not of type 'object'"),
    "studio_null": (None, "None is not of type 'object'"),
}


@pytest.mark.parametrize("studio", STUDIO_ACCEPTED.values(), ids=STUDIO_ACCEPTED.keys())
def test_manifest_accepts_studio_block(handler_manifest_example: dict, studio: dict) -> None:
    """Test that a well-formed studio block validates."""
    handler_manifest_example["studio"] = studio
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(("studio", "says"), STUDIO_REFUSED.values(), ids=STUDIO_REFUSED.keys())
def test_manifest_rejects_malformed_studio_block(
    handler_manifest_example: dict,
    studio: object,
    says: str,
) -> None:
    """Test that a malformed studio block fails validation for the rule the case breaks."""
    # Refused so a plugin never claims a Studio project type it is not eligible for.
    handler_manifest_example["studio"] = studio
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert says in error.value.message


def test_manifest_rejects_studio_eligible_that_is_not_an_object(
    handler_manifest_example: dict,
) -> None:
    """Test that a studio block whose eligible is a list fails validation."""
    handler_manifest_example["studio"] = {"eligible": ["build"], "current": "build"}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert "['build'] is not of type 'object'" in error.value.message


def test_manifest_rejects_studio_current_configure_and_install_not_eligible(
    handler_manifest_example: dict,
) -> None:
    """Test that current configure_and_install fails when eligible sets it false."""
    handler_manifest_example["studio"] = {
        "eligible": {"configure_and_install": False, "build": True},
        "current": "configure_and_install",
    }
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert error.value.message == (
        "studio.current names configure_and_install, which "
        "studio.eligible.configure_and_install sets false."
    )


# The plugin a customized plugin was copied from. Canvas Platform writes it, so a copy whose
# manifest `canvas validate` refuses could not be deployed.
PARENT: dict[str, Any] = {
    "name": "provider_availability",
    "publisher": "canvas",
    "version": "1.4.2",
}
PARENT_ACCEPTED: dict[str, Any] = {
    "parent_of_an_original": PARENT,
    "parent_of_a_copy_of_a_copy": {
        "name": "availability_utilization",
        "publisher": "acme",
        "version": "2.0.0",
        "parent": {**PARENT, "name": "availability_base", "parent": PARENT},
    },
    "parent_with_a_legacy_name": {**PARENT, "name": "Provider-Availability"},
}
PARENT_REFUSED: dict[str, tuple[Any, str]] = {
    "parent_missing_publisher": (
        {"name": "provider_availability", "version": "1.4.2"},
        "'publisher' is a required property",
    ),
    "parent_missing_version": (
        {"name": "provider_availability", "publisher": "canvas"},
        "'version' is a required property",
    ),
    "parent_unknown_key": ({**PARENT, "sha": "2e19ca7a"}, "'sha' was unexpected"),
    "parent_blank_name": ({**PARENT, "name": ""}, "'' should be non-empty"),
    "parent_nested_missing_name": (
        {**PARENT, "parent": {"publisher": "canvas", "version": "1.0.0"}},
        "'name' is a required property",
    ),
    "parent_nested_null": ({**PARENT, "parent": None}, "None is not of type 'object'"),
    "parent_not_object": ("provider_availability", "is not of type 'object'"),
}


@pytest.mark.parametrize("parent", PARENT_ACCEPTED.values(), ids=PARENT_ACCEPTED.keys())
def test_manifest_accepts_parent(handler_manifest_example: dict, parent: dict) -> None:
    """Test that a well-formed lineage validates, however many plugins it names."""
    handler_manifest_example["parent"] = parent
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(("parent", "says"), PARENT_REFUSED.values(), ids=PARENT_REFUSED.keys())
def test_manifest_rejects_malformed_parent(
    handler_manifest_example: dict,
    parent: object,
    says: str,
) -> None:
    """Test that a lineage malformed at any level fails validation for the rule it breaks."""
    handler_manifest_example["parent"] = parent
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert says in error.value.message


# What a listing offers other organizations. Canvas Platform checks a copy of these rules
# when a plugin is pushed, against the same ids. Change both together.
CUSTOMIZE_ONLY: dict[str, Any] = {"install": False, "customize": True}
OFFERS_BOTH: dict[str, Any] = {"install": True, "customize": True}
OFFERS_SHAPE = (
    "catalog offers takes exactly install and customize, each true or false, "
    'such as {"install": true, "customize": false}.'
)
OFFERS_AGENT = (
    "catalog offers sets customize true, which an agent's listing cannot, "
    "whatever its token_based_pricing."
)
OFFERS_ACCEPTED: dict[str, dict[str, Any]] = {
    "install_only": {"offers": {"install": True, "customize": False}},
    "customize_only": {"offers": CUSTOMIZE_ONLY},
    "both": {"offers": OFFERS_BOTH},
    "absent": {},
}
OFFERS_REFUSED: dict[str, tuple[dict[str, Any], str]] = {
    "both_false": (
        {"offers": {"install": False, "customize": False}},
        "catalog offers sets install and customize both false; set at least one to true.",
    ),
    "missing_install": ({"offers": {"customize": True}}, OFFERS_SHAPE),
    "missing_customize": ({"offers": {"install": True}}, OFFERS_SHAPE),
    "unknown_key": ({"offers": {**OFFERS_BOTH, "resell": True}}, OFFERS_SHAPE),
    "not_boolean": ({"offers": {"install": True, "customize": 1}}, OFFERS_SHAPE),
    "install_not_boolean": ({"offers": {"install": "yes", "customize": True}}, OFFERS_SHAPE),
    "null": ({"offers": None}, OFFERS_SHAPE),
    "not_an_object": ({"offers": ["install"]}, OFFERS_SHAPE),
    "with_pricing": (
        {"offers": OFFERS_BOTH, "pricing": [REPORT]},
        "catalog offers sets customize true, which a listing with pricing cannot.",
    ),
    "with_canvas_managed_vendor": (
        {
            "offers": CUSTOMIZE_ONLY,
            "vendors": [
                {"name": "Nabla", "relationship": "canvas_managed", "additional_fees": False}
            ],
        },
        "catalog offers sets customize true, which a listing with vendors cannot.",
    ),
    "with_self_managed_vendor": (
        {
            "offers": OFFERS_BOTH,
            "vendors": [
                {"name": "Twilio", "relationship": "self_managed", "additional_fees": True}
            ],
        },
        "catalog offers sets customize true, which a listing with vendors cannot.",
    ),
    "with_token_billing": (
        {**TOKEN_PRICED, "offers": OFFERS_BOTH},
        OFFERS_AGENT,
    ),
    "on_an_agent_without_token_billing": (
        {**AGENT_LISTING, "offers": OFFERS_BOTH},
        OFFERS_AGENT,
    ),
    "on_an_agent_with_tokens_included": (
        {**TOKENS_INCLUDED, "offers": CUSTOMIZE_ONLY},
        OFFERS_AGENT,
    ),
    "on_a_bundle": ({"offers": OFFERS_BOTH}, "A bundle carries no code of its own to customize."),
}


@pytest.mark.parametrize("overrides", OFFERS_ACCEPTED.values(), ids=OFFERS_ACCEPTED.keys())
def test_manifest_accepts_offers(handler_manifest_example: dict, overrides: dict) -> None:
    """Test that a listing offering install, customize, both or saying nothing validates."""
    handler_manifest_example["catalog"] = {**MINIMAL, **overrides}
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize("case", OFFERS_REFUSED)
def test_manifest_rejects_offers(handler_manifest_example: dict, case: str) -> None:
    """Test that offers nobody could be given fail validation, naming the field."""
    # Refused so a listing never offers a copy that is malformed, priced or empty of code.
    overrides, says = OFFERS_REFUSED[case]
    manifest = _bundle_manifest() if case == "on_a_bundle" else handler_manifest_example
    manifest["catalog"] = {**MINIMAL, **overrides}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(manifest)
    assert error.value.message == says


def test_manifest_accepts_a_bundle_offering_install_only() -> None:
    """Test that a bundle's listing may state the offers it does have."""
    validate_manifest_file(
        _bundle_manifest(catalog={**MINIMAL, "offers": OFFERS_ACCEPTED["install_only"]["offers"]})
    )


def test_manifest_accepts_pricing_on_an_install_only_listing(
    handler_manifest_example: dict,
) -> None:
    """Test that a priced listing that offers no copy validates."""
    handler_manifest_example["catalog"] = {
        **MINIMAL,
        "offers": {"install": True, "customize": False},
        "pricing": [REPORT],
    }
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(
    "billing", [TOKEN_PRICED, TOKENS_INCLUDED], ids=["token_priced", "tokens_included"]
)
def test_manifest_accepts_an_agent_offering_install_only(
    handler_manifest_example: dict, billing: dict
) -> None:
    """Test that an agent's listing may state that it offers no copy."""
    handler_manifest_example["catalog"] = {
        **billing,
        "offers": {"install": True, "customize": False},
    }
    validate_manifest_file(handler_manifest_example)


@pytest.mark.parametrize(
    "offers",
    [["customize"], {"install": True, "customize": 1}],
    ids=["not_an_object", "not_boolean"],
)
def test_manifest_names_the_shape_of_an_agents_malformed_offers(
    handler_manifest_example: dict, offers: object
) -> None:
    """Test that an agent's malformed offers are refused for their shape."""
    handler_manifest_example["catalog"] = {**TOKEN_PRICED, "offers": offers}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert error.value.message == OFFERS_SHAPE


# Canvas Platform's tests check the same cases, under the same ids. Change both together.
@pytest.mark.parametrize(
    ("added", "says"),
    [
        ({"offers": {"customize": True}}, OFFERS_SHAPE),
        ({"offers": CUSTOMIZE_ONLY, "token_based_pricing": True}, OFFERS_AGENT),
        ({"offers": CUSTOMIZE_ONLY, "pricing": "free"}, OFFERS_AGENT),
    ],
    ids=["malformed_offers", "billing_without_a_markup", "malformed_pricing"],
)
def test_manifest_judges_an_agents_offers_before_its_billing(
    handler_manifest_example: dict, added: dict[str, Any], says: str
) -> None:
    """Test that an agent's offers are refused before the billing fields that are also wrong."""
    handler_manifest_example["catalog"] = {**AGENT_LISTING, **added}
    with pytest.raises(ValidationError) as error:
        validate_manifest_file(handler_manifest_example)
    assert error.value.message == says


def test_manifest_rejects_a_catalog_that_is_not_an_object(handler_manifest_example: dict) -> None:
    """Test that a catalog written as a list is a validation error, not a crash."""
    handler_manifest_example["catalog"] = []
    with pytest.raises(ValidationError):
        validate_manifest_file(handler_manifest_example)
