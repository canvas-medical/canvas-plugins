"""LLM access for agents and handlers, through Canvas's inference gateway.

The plugin runner builds an :class:`LLMGateway` from the plugin's own
``INFERENCE_GATEWAY_URL`` and ``INFERENCE_GATEWAY_KEY`` secrets, which Platform sends
together and the plugin declares in its manifest ``variables``, the key ``sensitive: true``.
:meth:`LLMGateway.client` returns a :class:`GatewayClient`, which calls the gateway with
that key and the runner's attribution headers.

Plugin code gets the gateway in an agent's ``run()`` or as a handler's ``self.gateway``, one
per run or handler call, and cannot build one, read its key or host, or
change where a call goes or what it is attributed to: the key, host, and attribution are
private, the constructor takes a seal only :func:`build_gateway` holds, and the client
offers ``messages.create`` and ``messages.stream`` only. A failed call raises
:class:`GatewayError`, which carries the status, error type, and message but not the
request, and a stream offers its events, ``text_stream`` and ``get_final_message()``
only, so neither hands plugin code the request's headers or URL. Every call counts
toward the ceiling of the run the gateway was built for, and none is made once that run
has ended.
"""

import os
from collections.abc import Iterable, Iterator, Mapping
from typing import Any, Self
from urllib.parse import urlsplit, urlunsplit

import anthropic
import httpx2
from anthropic import Anthropic

from canvas_sdk.agents.run_record import RunDeadlineExceeded, RunRecorder, current_recorder

DEFAULT_MODEL = "claude-sonnet-4-6"

# The Anthropic client's own default.
DEFAULT_MAX_RETRIES = 2

GATEWAY_URL_VARIABLE = "INFERENCE_GATEWAY_URL"
GATEWAY_KEY_SECRET = "INFERENCE_GATEWAY_KEY"

# The URL is a plugin setting anyone who edits the plugin's settings on an instance can
# change, so it must name one of Canvas's own gateways before the key and prompts go there.
GATEWAY_HOSTS = frozenset({"inference.canvasmedical.com", "inference-dev.canvasmedical.com"})

# One more exact origin (scheme, host and port), set in the runner's own environment for a
# local fake gateway such as tools/adk_loadtest's. A plugin setting cannot set it.
ALLOWED_ORIGIN_VARIABLE = "INFERENCE_GATEWAY_ALLOWED_ORIGIN"

ATTRIBUTION_PREFIX = "x-canvas-"

# Request options that would change where a call goes or what it is attributed to.
_REFUSED_OPTIONS = frozenset({"extra_headers", "extra_query"})

# Held by build_gateway only; plugin code cannot name a module's underscored values.
_SEAL = object()


class LLMGatewayConfigurationError(RuntimeError):
    """The gateway URL or the plugin's gateway key is not set."""


class ModelCallLimitReached(RuntimeError):
    """The run has made as many model calls as its ceiling allows."""


class GatewayError(RuntimeError):
    """A model call through the gateway failed.

    ``status_code`` is the gateway's HTTP status, or None when no answer came (a timeout or
    a failed connection); ``error_type`` is the error's type, such as ``rate_limit_error``,
    ``timeout``, or ``connection_error``.
    """

    def __init__(self, message: str, *, status_code: int | None, error_type: str) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type

    @property
    def is_outage(self) -> bool:
        """Whether the same call may succeed later: no answer, a 5xx, or a 429."""
        return self.status_code is None or self.status_code >= 500 or self.status_code == 429


# What a model call can raise that carries the request: the client's errors, and a
# transport error the client lets through, as from reading a stream.
_REQUEST_BEARING_ERRORS = (anthropic.APIError, httpx2.HTTPError)


def gateway_error(exc: anthropic.APIError | httpx2.HTTPError) -> GatewayError:
    """``exc`` as a :class:`GatewayError`, without the request it carries. Not exported."""
    if isinstance(exc, anthropic.APIStatusError):
        body = exc.body if isinstance(exc.body, dict) else {}
        found = body.get("error")
        error: dict[str, Any] = found if isinstance(found, dict) else {}
        message = str(error.get("message") or exc.message)
        return GatewayError(
            message, status_code=exc.status_code, error_type=str(error.get("type") or "")
        )
    if isinstance(exc, anthropic.APITimeoutError):
        return GatewayError("The model call timed out.", status_code=None, error_type="timeout")
    return GatewayError(
        "The model call could not reach the gateway.",
        status_code=None,
        error_type="connection_error",
    )


def _calling(call: Any, *args: Any, **kwargs: Any) -> Any:
    """``call(...)``, an anthropic error raised as a :class:`GatewayError`.

    Raised outside the ``except`` block, so the anthropic error is not its context.
    """
    try:
        return call(*args, **kwargs)
    except _REQUEST_BEARING_ERRORS as exc:
        error = gateway_error(exc)
    raise error


def _converted(items: Iterable[Any]) -> Iterator[Any]:
    """``items``, an anthropic error while iterating raised as a :class:`GatewayError`."""
    iterator = iter(items)
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            return
        except _REQUEST_BEARING_ERRORS as exc:
            error = gateway_error(exc)
        else:
            yield item
            continue
        raise error


class GatewayStream:
    """A streamed model call: its events, its text as written, and its final message."""

    def __init__(self, manager: Any) -> None:
        self._manager = manager
        self._stream: Any = None

    def __enter__(self) -> Self:
        self._stream = _calling(self._manager.__enter__)
        return self

    def __exit__(self, *exc: object) -> None:
        self._manager.__exit__(*exc)

    def __iter__(self) -> Iterator[Any]:
        """The stream's events, such as a ``text`` event for each piece of the reply."""
        return _converted(self._stream)

    @property
    def text_stream(self) -> Iterator[str]:
        """The reply's text as the model writes it."""
        return _converted(self._stream.text_stream)

    def get_final_message(self) -> Any:
        """The whole reply, once the stream has ended."""
        return _calling(self._stream.get_final_message)


class GatewayMessages:
    """``messages.create`` and ``messages.stream``, each counted against the run's ceiling.

    The run is the one the client was built in, whatever thread later makes the call.
    """

    def __init__(self, client: Anthropic, recorder: RunRecorder | None = None) -> None:
        self._client = client
        self._recorder = recorder

    def create(self, **request: Any) -> Any:
        """Make one model call through the gateway; see ``anthropic`` ``messages.create``.

        Raises :class:`GatewayError` when the call fails. A streamed call goes through
        :meth:`stream`, which hands back only its events and reply; ``stream=True`` here
        would return the client's raw stream, which holds the response.
        """
        if request.get("stream"):
            raise ValueError("Stream a call with messages.stream, not create(stream=True).")
        client = self._within_deadline(request)
        count_model_call(request, self._recorder)
        return _calling(client.messages.create, **request)

    def stream(self, **request: Any) -> GatewayStream:
        """Stream one model call through the gateway; see ``anthropic`` ``messages.stream``.

        Use it as a context manager. Raises :class:`GatewayError` when the call fails.
        """
        client = self._within_deadline(request)
        count_model_call(request, self._recorder)
        return GatewayStream(_calling(client.messages.stream, **request))

    def _within_deadline(self, request: dict[str, Any]) -> Anthropic:
        """The client for one call in a run: each attempt gets the time left split across
        the first try and every retry, read when the call is made, and a ``timeout`` in
        ``request`` may shorten that but never lengthen it.

        Raises :class:`RunDeadlineExceeded` with no time left. Outside a run, the client
        and ``request`` are as given.
        """
        left = self._recorder.seconds_left() if self._recorder is not None else None
        if left is None:
            return self._client
        if left <= 0:
            raise RunDeadlineExceeded("the run reached its deadline")
        attempt = left / (self._client.max_retries + 1)
        asked = request.pop("timeout", None)
        if isinstance(asked, int | float) and not isinstance(asked, bool) and asked > 0:
            attempt = min(attempt, float(asked))
        return self._client.with_options(timeout=attempt)


class GatewayClient:
    """A client for the inference gateway, offering only model calls.

    Its host, key, and attribution headers are fixed by the gateway that built it.
    """

    def __init__(self, client: Anthropic, recorder: RunRecorder | None = None) -> None:
        self._client = client
        self.messages = GatewayMessages(client, recorder)


def count_model_call(request: Mapping[str, Any], recorder: RunRecorder | None = None) -> None:
    """Count a model call against the run's ceiling, refusing options the gateway owns.

    ``recorder`` is the run the client was built in, or the current one. Raises
    :class:`ModelCallLimitReached` at the ceiling and once that run has ended. Not exported
    to plugin code.
    """
    if refused := sorted(_REFUSED_OPTIONS & request.keys()):
        raise ValueError(f"The gateway sets its own {', '.join(refused)}; leave them out.")
    recorder = recorder or current_recorder.get()
    if recorder is not None and recorder.closed:
        raise ModelCallLimitReached("The run has ended; it makes no more model calls.")
    if recorder is not None and not recorder.reserve_model_call():
        raise ModelCallLimitReached(f"The run has made its {recorder.max_model_calls} model calls.")


class LLMGateway:
    """LLM access handed to :meth:`AgentPlugin.run`, or set as a handler's ``gateway``.

    ``model`` is a default for agents that do not choose their own; the gateway
    refuses a model the organization has not enabled. Only the platform builds one.
    """

    def __init__(
        self,
        *,
        seal: object,
        base_url: str,
        api_key: str,
        model: str = DEFAULT_MODEL,
        attribution: Mapping[str, str] | None = None,
        recorder: RunRecorder | None = None,
    ) -> None:
        if seal is not _SEAL:
            raise TypeError(
                "Only the platform builds a gateway; an agent receives one in run(), "
                "a handler as self.gateway."
            )
        self._base_url = base_url
        self._api_key = api_key
        self._attribution = dict(attribution or {})
        self._model = model
        # The run the gateway was built for: a client built from it later, as from a
        # module-level copy kept past the run, counts against that run and is refused
        # once it has ended.
        self._recorder = recorder

    @property
    def model(self) -> str:
        """The default model for calls that name none."""
        return self._model

    def __repr__(self) -> str:
        return f"LLMGateway(model={self._model!r})"

    def with_model(self, model: str) -> "LLMGateway":
        """This gateway with ``model`` as its default: same URL, key, and attribution."""
        if model == self._model:
            return self
        return LLMGateway(
            seal=_SEAL,
            base_url=self._base_url,
            api_key=self._api_key,
            model=model,
            attribution=self._attribution,
            recorder=self._recorder,
        )

    def client(self, *, max_retries: int = DEFAULT_MAX_RETRIES) -> GatewayClient:
        """A client for the gateway, carrying the attribution headers.

        ``max_retries`` is at most ``DEFAULT_MAX_RETRIES``. In a platform run, each call's
        attempts share the time left before the run's deadline, so retries cannot carry a
        call past it. Raises :class:`ModelCallLimitReached` once the gateway's run has ended.
        """
        recorder = self._recorder or current_recorder.get()
        if recorder is not None and recorder.closed:
            raise ModelCallLimitReached("The run has ended; it makes no more model calls.")
        return GatewayClient(
            Anthropic(
                api_key=self._api_key,
                base_url=self._base_url,
                max_retries=min(max(max_retries, 0), DEFAULT_MAX_RETRIES),
                default_headers={
                    f"{ATTRIBUTION_PREFIX}{name}": value
                    for name, value in self._attribution.items()
                    if value
                },
            ),
            recorder,
        )


def build_gateway(
    *,
    base_url: str,
    api_key: str,
    model: str = DEFAULT_MODEL,
    attribution: Mapping[str, str] | None = None,
    recorder: RunRecorder | None = None,
) -> LLMGateway:
    """Build a gateway; the runner's and tests' way in, not exported to plugin code.

    ``recorder`` is the run the gateway is for; without one, a client counts against the
    run current when it is built.
    """
    return LLMGateway(
        seal=_SEAL,
        base_url=base_url,
        api_key=api_key,
        model=model,
        attribution=attribution,
        recorder=recorder,
    )


# Secrets the plugin runner keeps from an agent: its gateway key and URL, which the runner
# turns into the agent's gateway, and the GraphQL token handlers get.
AGENT_WITHHELD_SECRETS = frozenset({GATEWAY_KEY_SECRET, GATEWAY_URL_VARIABLE, "graphql_jwt"})


def agent_secrets(secrets: Mapping[str, object]) -> dict[str, str]:
    """The plugin's variables as an agent sees them, a copy with the withheld ones left out."""
    return {
        name: str(value)
        for name, value in secrets.items()
        if name not in AGENT_WITHHELD_SECRETS and value is not None
    }


def gateway_from_plugin_secrets(
    secrets: Mapping[str, object],
    *,
    plugin: str,
    agent: str,
    run_id: str = "",
    instance: str = "",
    model: str = DEFAULT_MODEL,
    recorder: RunRecorder | None = None,
) -> LLMGateway:
    """Build a gateway from the plugin's gateway URL and key secrets.

    Called by the runner, which stamps the attribution with the plugin, agent and
    run it is executing.
    """
    base_url = str(secrets.get(GATEWAY_URL_VARIABLE) or "").strip()
    key = str(secrets.get(GATEWAY_KEY_SECRET) or "").strip()
    missing = [
        name
        for name, value in ((GATEWAY_URL_VARIABLE, base_url), (GATEWAY_KEY_SECRET, key))
        if not value
    ]
    if missing:
        noun = "plugin secret" if len(missing) == 1 else "plugin secrets"
        raise LLMGatewayConfigurationError(
            f"Agent LLM access is not configured: {noun} {' and '.join(missing)} unset."
        )
    if not _is_allowed_gateway(base_url):
        raise LLMGatewayConfigurationError(
            f"Agent LLM access is not configured: plugin secret {GATEWAY_URL_VARIABLE} "
            "is not Canvas's inference gateway."
        )
    return build_gateway(
        base_url=base_url,
        api_key=key,
        model=model,
        attribution={"instance": instance, "plugin": plugin, "agent": agent, "run-id": run_id},
        recorder=recorder,
    )


def _is_allowed_gateway(url: str) -> bool:
    """Whether ``url`` names a Canvas gateway, or the origin the runner's environment allows."""
    parts = urlsplit(url)
    # urlsplit drops tabs and newlines, so the URL sent must be the URL checked.
    if urlunsplit(parts) != url or "@" in parts.netloc:
        return False
    if parts.scheme == "https" and parts.hostname in GATEWAY_HOSTS:
        return True
    allowed = os.environ.get(ALLOWED_ORIGIN_VARIABLE, "").strip()
    return bool(allowed) and f"{parts.scheme}://{parts.netloc}" == allowed


__exports__ = (
    "GatewayClient",
    "GatewayError",
    "GatewayStream",
    "LLMGateway",
    "LLMGatewayConfigurationError",
    "ModelCallLimitReached",
)
