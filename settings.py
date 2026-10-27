import logging
import os
import sys
from pathlib import Path
from typing import Any, cast
from urllib import parse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
from env_tools import env_to_bool

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.resolve()

FOURTEEN_DAYS = 60 * 60 * 24 * 14

ENV = os.getenv("ENV", "development")
IS_PRODUCTION = ENV == "production"
IS_PRODUCTION_CUSTOMER = env_to_bool("IS_PRODUCTION_CUSTOMER", IS_PRODUCTION)
IS_TESTING = env_to_bool("IS_TESTING", "pytest" in sys.argv[0] or sys.argv[0] == "-c")
IS_SCRIPT = env_to_bool("IS_SCRIPT", "plugin_runner.py" not in sys.argv[0])
PLUGIN_POOL_DEBUG = env_to_bool("PLUGIN_POOL_DEBUG")
CUSTOMER_IDENTIFIER = os.getenv("CUSTOMER_IDENTIFIER", "local")
INSTALLATION_TIME_ZONE = os.getenv("INSTALLATION_TIME_ZONE", "UTC")
HOSTNAME = os.getenv("HOSTNAME", "")
APP_NAME = os.getenv("APP_NAME")

if PLUGIN_POOL_DEBUG:
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter("[%(process)d:%(thread)d] %(name)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)

    pool_logger = logging.getLogger("psycopg.pool")
    pool_logger.setLevel(logging.DEBUG)
    pool_logger.addHandler(handler)

INTEGRATION_TEST_URL = os.getenv("INTEGRATION_TEST_URL")
INTEGRATION_TEST_CLIENT_ID = os.getenv("INTEGRATION_TEST_CLIENT_ID")
INTEGRATION_TEST_CLIENT_SECRET = os.getenv("INTEGRATION_TEST_CLIENT_SECRET")

GRAPHQL_ENDPOINT = os.getenv("GRAPHQL_ENDPOINT", "http://localhost:8000/plugins-graphql")
REDIS_ENDPOINT = os.getenv("REDIS_ENDPOINT", f"redis://{APP_NAME}-redis:6379")
CANVAS_SDK_PLUGINS_CACHE_LOCATION = os.getenv(
    "CANVAS_SDK_PLUGINS_CACHE_LOCATION", "plugin_io_plugins_cache"
)
CANVAS_SDK_CACHE_TIMEOUT_SECONDS = int(os.getenv("CANVAS_SDK_CACHE_TIMEOUT", FOURTEEN_DAYS))
# Every plugin on an instance shares this cache, so Django's default of 300 entries
# culls keys across plugins far too early.
PLUGINS_CACHE_MAX_ENTRIES = int(os.getenv("PLUGINS_CACHE_MAX_ENTRIES", 1_000_000))


METRICS_ENABLED = env_to_bool("PLUGINS_METRICS_ENABLED", not IS_SCRIPT)

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "canvas_sdk.v1",
]

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "This value is the key to securing signed data – it is vital you keep this secure, or attackers could use it to generate their own signed values.",
)

# Use BigAutoField for Default Primary Key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CANVAS_SDK_DB_NAME = os.getenv("CANVAS_SDK_DB_NAME", "home-app")
CANVAS_SDK_DB_USERNAME = os.getenv("CANVAS_SDK_DB_USERNAME", "canvas_sdk_read_only")
CANVAS_SDK_DB_PASSWORD = os.getenv("CANVAS_SDK_DB_PASSWORD", "canvas_sdk_read_only")
CANVAS_SDK_DB_HOST = os.getenv("CANVAS_SDK_DB_HOST", "home-app-db")
CANVAS_SDK_DB_PORT = os.getenv("CANVAS_SDK_DB_PORT", "5432")
CANVAS_SDK_DB_URL = os.getenv("DATABASE_URL")

if IS_TESTING:
    CANVAS_SDK_DB_BACKEND = "sqlite3"
elif CANVAS_SDK_DB_URL:
    CANVAS_SDK_DB_BACKEND = "postgres"
else:
    # Default to sqlite3 for local development if no DATABASE_URL is set
    CANVAS_SDK_DB_BACKEND = "sqlite3" if IS_SCRIPT else "postgres"

PLUGIN_RUNNER_MAX_WORKERS = int(os.getenv("PLUGIN_RUNNER_MAX_WORKERS", "5"))


def agent_run_limit(requested: str | None) -> int:
    """How many agent runs the plugin runner holds at once; at least 1, defaulting to 4.

    Agent runs hold a thread for their whole LLM loop, so they get their own threads on
    top of PLUGIN_RUNNER_MAX_WORKERS, which stay free for events.
    """
    return max(1, int(requested)) if requested else 4


PLUGIN_RUNNER_MAX_AGENT_RUNS = agent_run_limit(os.getenv("PLUGIN_RUNNER_MAX_AGENT_RUNS"))


def extended_agent_run_limit(requested: str | None, agent_runs: int) -> int:
    """How many of the agent runs may be extended ones; defaults to 1.

    An extended run (its manifest sets `run_seconds` above the default) holds its thread
    for longer, so at least one agent run is always left for the others whenever there
    is more than one.
    """
    limit = max(1, int(requested)) if requested else 1
    return min(limit, max(1, agent_runs - 1))


PLUGIN_RUNNER_MAX_EXTENDED_AGENT_RUNS = extended_agent_run_limit(
    os.getenv("PLUGIN_RUNNER_MAX_EXTENDED_AGENT_RUNS"), PLUGIN_RUNNER_MAX_AGENT_RUNS
)

# Seconds the plugin runner keeps answering calls after SIGTERM before it stops. The processes
# that call it are stopped by the same signal and drain their in-flight work, which fires plugin
# events; the default fits inside a 10 second container stop timeout.
PLUGIN_RUNNER_SHUTDOWN_DRAIN_SECONDS = float(os.getenv("PLUGIN_RUNNER_SHUTDOWN_DRAIN_SECONDS", "8"))
CONN_HEALTH_CHECKS_ENABLED = env_to_bool("CONN_HEALTH_CHECKS_ENABLED", True)

# How many sub-agents one run_subagents call runs at once, each on its own thread with its
# own database connection; canvas_sdk.agents.subagent.MAX_PARALLEL, which importing here
# would load the SDK's models before settings finish.
SUBAGENT_MAX_PARALLEL = 8


# How many runs still going after their call ended may have their slots freed for other
# runs; the plugin runner keeps a run's slots past this, so blocked code cannot pile up.
PLUGIN_RUNNER_MAX_ORPHANED_AGENT_RUNS = PLUGIN_RUNNER_MAX_AGENT_RUNS


def database_pool_max(
    requested: str | None, *, workers: int, agent_runs: int, orphaned_runs: int
) -> int:
    """The database pool's size, or ``requested`` when set.

    Each worker and agent run gets 2 active connections, and each agent run one more for
    every sub-agent it can run at once, so a run fanning out to sub-agents never leaves
    event handling waiting on the pool. A run whose call ended keeps its connections while
    its slot goes to a new run, so those runs are counted on top.
    """
    if requested:
        return int(requested)
    runs = agent_runs + orphaned_runs
    return (workers + runs) * 2 + runs * SUBAGENT_MAX_PARALLEL


PLUGIN_RUNNER_DATABASE_POOL_MAX = database_pool_max(
    os.getenv("PLUGIN_RUNNER_DATABASE_POOL_MAX"),
    workers=PLUGIN_RUNNER_MAX_WORKERS,
    agent_runs=PLUGIN_RUNNER_MAX_AGENT_RUNS,
    orphaned_runs=PLUGIN_RUNNER_MAX_ORPHANED_AGENT_RUNS,
)


def database_pool_max_idle(requested: str | None) -> int:
    """Seconds between the pool's checks to close an idle connection; at least 1, defaulting to 10.

    Each check closes at most one connection above min_size, and only when the pool never ran
    out during the interval, so this sets how fast the pool drains back after a burst. Left
    unset, psycopg_pool waits 600 seconds and the pool holds its peak for hours, each
    connection a database backend using memory. 0 would reschedule the check with no delay
    and spin a thread.
    """
    return max(1, int(requested)) if requested else 10


PLUGIN_RUNNER_DATABASE_POOL_MAX_IDLE = database_pool_max_idle(
    os.getenv("PLUGIN_RUNNER_DATABASE_POOL_MAX_IDLE")
)

if CANVAS_SDK_DB_BACKEND == "postgres":
    db_config: dict[str, Any] = {
        "ENGINE": "django.db.backends.postgresql",
        "CONN_HEALTH_CHECKS": CONN_HEALTH_CHECKS_ENABLED,
        "OPTIONS": {
            "pool": {
                "min_size": 2,
                "max_size": PLUGIN_RUNNER_DATABASE_POOL_MAX,
                "max_idle": PLUGIN_RUNNER_DATABASE_POOL_MAX_IDLE,
            }
        },
    }

    if CANVAS_SDK_DB_URL:
        parsed_url = parse.urlparse(CANVAS_SDK_DB_URL)
        db_config.update(
            {
                "NAME": parsed_url.path[1:],
                "USER": os.getenv("CANVAS_SDK_DATABASE_ROLE"),
                "PASSWORD": os.getenv("CANVAS_SDK_DATABASE_ROLE_PASSWORD"),
                "HOST": parsed_url.hostname,
                "PORT": parsed_url.port,
            }
        )
    else:
        db_config.update(
            {
                "NAME": CANVAS_SDK_DB_NAME,
                "USER": CANVAS_SDK_DB_USERNAME,
                "PASSWORD": CANVAS_SDK_DB_PASSWORD,
                "HOST": CANVAS_SDK_DB_HOST,
                "PORT": CANVAS_SDK_DB_PORT,
            }
        )

    DATABASES = {"default": db_config}

elif CANVAS_SDK_DB_BACKEND == "sqlite3":
    SQLITE_DB_PATH = BASE_DIR / "canvas_db.sqlite3"
    SQLITE_WRITE_MODE_DATABASE = {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": str(SQLITE_DB_PATH),
    }

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": f"file:{SQLITE_DB_PATH}?mode=ro",
            "OPTIONS": {"uri": True},
        }
    }


else:
    raise ImproperlyConfigured(
        "Unsupported database backend specified in 'CANVAS_SDK_DB_BACKEND' setting. "
        "Supported values are 'postgres' and 'sqlite3'."
    )

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
MEDIA_S3_BUCKET_NAME = os.getenv("MEDIA_S3_BUCKET_NAME", "canvas-client-media")

# ONTOLOGIES_SIGNING_KEY = os.getenv("ONTOLOGIES_SIGNING_KEY", "")
# Every deployed instance sets this; the fallback is so local development and
# tests need no configuration. `plugin_runner.main` refuses to serve without a
# key, so an empty value never reaches a token.
PLUGIN_RUNNER_SIGNING_KEY = os.getenv(
    "PLUGIN_RUNNER_SIGNING_KEY",
    "" if IS_PRODUCTION else "insecure-signing-key-not-for-production",
)
# SCIENCE_SIGNING_KEY = os.getenv("SCIENCE_SIGNING_KEY", "")

PLUGIN_DIRECTORY = os.getenv(
    "PLUGIN_DIRECTORY",
    (
        "/plugin-runner/custom-plugins"
        if IS_PRODUCTION
        else (BASE_DIR / "plugin_runner/tests/data/plugins").as_posix()
        if IS_TESTING
        else (BASE_DIR / "custom-plugins").as_posix()
    ),
)
# Container-local file the runner stamps with its event registry version; home-app
# reads it to decide which events it can skip. Unset disables the stamp.
PLUGIN_RUNNER_EVENT_REGISTRY_PATH = os.getenv("PLUGIN_RUNNER_EVENT_REGISTRY_PATH")
# Unix socket the runner also serves gRPC on, for callers outside its network namespace.
PLUGIN_RUNNER_GRPC_SOCKET = os.getenv("PLUGIN_RUNNER_GRPC_SOCKET")
# Hosts the runner may reach over HTTP, comma- or space-separated (`example.com`,
# `*.example.com`). Set, it confines the runner's network to these plus its own
# services (see `plugin_runner.egress`); unset, the runner's network is not confined.
PLUGIN_RUNNER_EGRESS_ALLOWLIST = os.getenv("PLUGIN_RUNNER_EGRESS_ALLOWLIST", "")
PLUGINS_PUBSUB_CHANNEL = os.getenv("PLUGINS_PUBSUB_CHANNEL", default="plugins")
CHANNEL_NAME = f"{CUSTOMER_IDENTIFIER}:{PLUGINS_PUBSUB_CHANNEL}"
MANIFEST_FILE_NAME = "CANVAS_MANIFEST.json"

SECRETS_FILE_NAME = "SECRETS.json"

SENTRY_DSN = os.getenv("SENTRY_DSN")


if IS_SCRIPT:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        },
        "plugins": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "KEY_PREFIX": CUSTOMER_IDENTIFIER,
            "LOCATION": "plugins_cache",
            "TIMEOUT": CANVAS_SDK_CACHE_TIMEOUT_SECONDS,
            "OPTIONS": {"MAX_ENTRIES": PLUGINS_CACHE_MAX_ENTRIES},
        },
    }
else:
    CACHES = {
        "plugins": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "KEY_PREFIX": CUSTOMER_IDENTIFIER,
            "LOCATION": CANVAS_SDK_PLUGINS_CACHE_LOCATION,
            "TIMEOUT": CANVAS_SDK_CACHE_TIMEOUT_SECONDS,
            "OPTIONS": {"MAX_ENTRIES": PLUGINS_CACHE_MAX_ENTRIES},
        }
    }

LOGSTASH_HOST = os.getenv("PLUGINS_LOGSTASH_URL")
LOGSTASH_PORT = (
    int(cast(str, os.getenv("PLUGINS_LOGSTASH_PORT")))
    if os.getenv("PLUGINS_LOGSTASH_PORT")
    else None
)
LOGSTASH_PROTOCOL = os.getenv("PLUGINS_LOGSTASH_PROTOCOL", "logger.logstash.HttpTransport")
