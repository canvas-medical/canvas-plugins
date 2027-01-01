import contextlib
import datetime
import json
import logging
import re
import sys
import traceback
from logging import LogRecord
from types import TracebackType
from typing import Any

import requests
from django.conf import settings

# (connect, read): a hung connection would otherwise hold the async worker, which also
# expires queued events, until the OS gives up on it.
LOGSTASH_TIMEOUT_SECONDS = (5, 30)


class HttpTransport:
    """
    Send messages to Logstash in V1 format.
    """

    def __init__(self, host: str, **kwargs: Any) -> None:
        self.url = host

        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def send(self, events: list[bytes], **kwargs: Any) -> None:
        """Send a batch of events to Logstash as one JSON array.

        Logstash's json codec turns each array element into its own event. Raising makes the
        async worker requeue the batch, so network errors, 5xx, and 429 raise. A 401, 403, or
        404 means the URL or credential is wrong for every event, so the batch is reported and
        dropped. Any other 4xx (such as a 413 for an oversized batch) is resent one event at a
        time and each event Logstash still rejects is reported and dropped; if one of those
        resends raises, the events already delivered are resent with the requeued batch.
        """
        batch = [event.strip() for event in events]
        if len(batch) == 1:
            self._send_one(batch[0])
            return

        status_code = self._post(b"[" + b",".join(batch) + b"]")
        if status_code in (401, 403, 404):
            print("Logstash rejected a batch of", len(batch), "events:", status_code)
        elif status_code >= 400:
            for event in batch:
                self._send_one(event)

    def _send_one(self, event: bytes) -> None:
        status_code = self._post(event)
        if status_code >= 400:
            print("Logstash rejected an event:", status_code)

    def _post(self, body: bytes) -> int:
        """POST one request body and return the status code, raising on retryable failures."""
        response = self.session.post(self.url, data=body, timeout=LOGSTASH_TIMEOUT_SECONDS)
        if response.status_code == 429 or response.status_code >= 500:
            response.raise_for_status()
        return response.status_code

    def close(self) -> None:
        """Close the transport."""


ExcInfo = tuple[type[BaseException], BaseException, TracebackType | None]


def _figure_out_exc_info(v: Any) -> ExcInfo:
    """
    Depending on the Python version will try to do the smartest thing possible
    to transform *v* into an ``exc_info`` tuple.
    """
    if isinstance(v, BaseException):
        return v.__class__, v, v.__traceback__

    if isinstance(v, tuple):
        return v

    if v:
        return sys.exc_info()  # type: ignore[return-value]

    return v


def _json_default(obj: Any) -> str:
    """
    Coerce everything to strings. All objects representing time get output as
    ISO8601.
    """
    if isinstance(obj, datetime.datetime | datetime.date | datetime.time):
        return obj.isoformat()

    return str(obj)


class LogstashFormatterV1(logging.Formatter):
    """
    A custom formatter to prepare logs to be shipped out to logstash V1 format.
    """

    unwanted_fields = [
        "args",
        "created",
        "filename",
        "funcName",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "request",
        "response",
        "threadName",
    ]

    mappings = {
        "levelname": "log_level",
        "name": "log_name",
    }

    def __init__(self) -> None:
        super().__init__()

        self.defaults = {
            "app": "plugin-runner",
            "customer": settings.CUSTOMER_IDENTIFIER,
            "plugin_context": True,
        }

        self.source_host = settings.HOSTNAME

    @staticmethod
    def get_location(fields: dict) -> str:
        """
        Format the log location in a way that saves some bytes.
        """
        path = "?"

        if "pathname" in fields:
            path = re.sub(r"^/plugin-runner/", "", fields["pathname"])
            path = re.sub(r"^/usr/local/lib/python3.\d\d/dist-packages/", "", path)
            path = re.sub(r"^/venvs/plugin-runner/lib/python3.\d\d/site-packages/", "", path)
        elif "filename" in fields:
            path = fields["filename"]

        return "{}:{}".format(path, fields.get("lineno", "?"))

    @staticmethod
    def get_method(fields: dict) -> str:
        """
        Get the method that originated the log.
        """
        return "{}.{}:{}".format(
            fields.get("name", "?"), fields.get("module", "?"), fields.get("funcName", "?")
        )

    def format(self, record: LogRecord) -> str:
        """
        Format a log record to JSON, if the message is a dict assume an empty
        message and use the dict as additional fields.
        """
        fields = record.__dict__.copy()

        if "msg" in fields and isinstance(fields["msg"], dict):
            msg = fields.pop("msg")

            # if the dict has an "event" key, use that as the message
            # to avoid conflicts with other message types that use event as an object.
            if "event" in msg:
                fields["message"] = msg.pop("event")

            fields.update(msg)
        elif "msg" in fields and "message" not in fields:
            msg = record.getMessage()

            del fields["msg"]

            with contextlib.suppress(KeyError, IndexError, ValueError):
                msg = msg.format(**fields)

            fields["message"] = msg

        if "exc_info" in fields:
            if fields["exc_info"]:
                exc_info = _figure_out_exc_info(fields["exc_info"])
                # exception() outside an except block records (None, None, None)
                if exc_info[0] is not None:
                    fields["exception_message"] = str(exc_info[1])
                    fields["exception_type"] = (
                        f"{exc_info[0].__module__}.{exc_info[0].__qualname__}"
                    )
                    fields["stack_trace"] = traceback.format_exception(*exc_info)
            del fields["exc_info"]

        if "exc_text" in fields and not fields["exc_text"]:
            del fields["exc_text"]

        now = datetime.datetime.now(datetime.UTC)

        base_log = {
            "@timestamp": now.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "@version": 1,
            "location": self.get_location(fields),
            "method": self.get_method(fields),
            "source_host": self.source_host,
        }

        for field in self.unwanted_fields:
            if field in fields:
                del fields[field]

        # Remove None fields (like `params` most of the time) and empty
        # argument lists (like `args` most of the time)
        fields = {key: value for key, value in fields.items() if value is not None and value != []}

        # Rename fields with mapping set
        for old_name, new_name in self.mappings.items():
            if old_name in fields:
                fields[new_name] = fields.pop(old_name)

        base_log.update(fields)

        log_record = self.defaults.copy()
        log_record.update(base_log)

        return json.dumps(log_record, default=_json_default)


class LogstashFormatterECS(logging.Formatter):
    """
    A custom formatter to prepare logs to be shipped out to logstash ECS format.
    """

    def __init__(self) -> None:
        super().__init__()

        self.defaults = {
            "service": {"name": "plugin-runner"},
            "labels": {"customer": settings.CUSTOMER_IDENTIFIER},
            "host": {"name": settings.HOSTNAME},
        }

    def format(self, record: LogRecord) -> str:
        """
        Format a log record to JSON, if the message is a dict assume an empty
        message and use the dict as additional fields.
        """
        fields = record.__dict__.copy()

        if "msg" in fields and isinstance(fields["msg"], dict):
            msg = fields.pop("msg")

            # if the dict has an "event" key, use that as the message
            # to avoid conflicts with other message types that use event as an object.
            if "event" in msg:
                fields["message"] = msg.pop("event")

            fields.update(msg)
        elif "msg" in fields and "message" not in fields:
            msg = record.getMessage()

            del fields["msg"]

            with contextlib.suppress(KeyError, IndexError, ValueError):
                msg = msg.format(**fields)

            fields["message"] = msg

        if "exc_info" in fields:
            if fields["exc_info"]:
                exc_info = _figure_out_exc_info(fields["exc_info"])
                # exception() outside an except block records (None, None, None)
                if exc_info[0] is not None:
                    fields["exception_message"] = str(exc_info[1])
                    fields["exception_type"] = (
                        f"{exc_info[0].__module__}.{exc_info[0].__qualname__}"
                    )
                    fields["stack_trace"] = traceback.format_exception(*exc_info)
            del fields["exc_info"]

        if "exc_text" in fields and not fields["exc_text"]:
            del fields["exc_text"]

        now = datetime.datetime.now(datetime.UTC)

        # The plugin log data streams map message as text, and Logstash cannot parse the NaN
        # or Infinity json.dumps writes for a non-finite float, so ship anything else as JSON text.
        message = fields.get("message", "")
        if not isinstance(message, str):
            message = json.dumps(message, default=_json_default)

        plugin_name = fields.get("plugin_name")
        handler_name = fields.get("handler_name")

        plugin_labels: dict[str, str] = {}
        if plugin_name:
            plugin_labels["plugin"] = plugin_name
        if handler_name:
            plugin_labels["handler"] = handler_name

        log_record = {
            **self.defaults,
            "@timestamp": now.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "message": message,
            "log": {
                "level": fields.get("levelname", ""),
            },
            **(
                {"labels": {**self.defaults.get("labels", {}), **plugin_labels}}
                if plugin_labels
                else {}
            ),
            **(
                {
                    "error": {
                        "message": fields["exception_message"],
                        "type": fields["exception_type"],
                        "stack_trace": fields["stack_trace"],
                    }
                }
                if "exception_message" in fields
                else {}
            ),
        }

        return json.dumps(log_record, default=_json_default)


__exports__ = ()
