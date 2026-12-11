"""
Deletes the Redis Iris services that scripts/create_iris_services.py created: Agent Memory, Intent Router, Agent Playbooks and
Context Gateway. Use it to start again, or to clean up after a workshop.

DELETING CANNOT BE UNDONE. Everything a service holds goes with it: every session and memory, every intent, every FAQ and Skill.

It deletes nothing until you add --yes. Without it, it only lists what it would delete:

    uv run python scripts/teardown_iris_services.py --name redis-iris-shop
    uv run python scripts/teardown_iris_services.py --name redis-iris-shop --yes

You say which services to delete with --name, or --database-id, or both (a service has to match both). It never deletes
anything without one of them. A service matches --database-id when it lives on that database, so --database-id 14834452 means
"every Iris service on that database". The Context Gateway has no database of its own to match, so it is matched by --name only.

What it does not delete:

  - the Redis database, and the data in it that is not an Iris service's;
  - the keys of the services. Deleting a service does not revoke its keys. List them with `iris identity keys list`;
  - the settings in your .env. Remove the IRIS_* lines yourself, or run create_iris_services.py again, which replaces them.

It uses the same two keys as create_iris_services.py (REDIS_API_ACCOUNT_KEY and REDIS_API_USER_KEY in your .env).
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_FOLDER = Path(__file__).parent.parent
CONFIG_FOLDER = Path(__file__).parent / "iris_config"
ENV_FILE = PROJECT_FOLDER / ".env"

# For each kind of service: its name for the iris tool, what to call it, and the fields that may hold its ID
SERVICES = [
    {"command": "context-gateway", "label": "Context Gateway", "id_fields": ["gatewayId", "id"]},
    {"command": "agent-playbooks", "label": "Agent Playbooks", "id_fields": ["playbookId", "id"]},
    {"command": "intent-router", "label": "Intent Router", "id_fields": ["routerId", "id"]},
    {"command": "agent-memory", "label": "Agent Memory", "id_fields": ["storeId", "id"]},
]


def read_arguments() -> argparse.Namespace:
    """Read what you typed after the script's name."""

    parser = argparse.ArgumentParser(description="Delete the Redis Iris services that create_iris_services.py created.")
    parser.add_argument("--name", help="delete the services with exactly this name")
    parser.add_argument("--database-id", help="delete the services that live on this database")
    parser.add_argument("--yes", action="store_true", help="really delete (without it, only list what would be deleted)")
    return parser.parse_args()


def fail(message: str) -> None:
    """Stop with a message."""

    print(f"✗ {message}")
    sys.exit(1)


def run_iris(arguments: list[str], cloud_environment: dict[str, str]) -> subprocess.CompletedProcess:
    """Run one `iris` command and return its result, whether it worked or not."""

    command = [sys.executable, "-m", "redis_iris", "--no-input", *arguments]
    return subprocess.run(command, env=cloud_environment, cwd=PROJECT_FOLDER, capture_output=True, text=True)


def read_items(output: str) -> list[dict]:
    """The services in the output of a `list` command. It is a list, or an object that holds one."""

    if not output.strip():
        return []
    data = json.loads(output)
    if isinstance(data, list):
        return data
    for value in data.values():
        if isinstance(value, list):
            return value
    return []


def first_value(item: dict, field_names: list[str]) -> str | None:
    """The first of these fields that the item has."""

    for field_name in field_names:
        value = item.get(field_name)
        if value:
            return str(value)
    return None


def database_of(item: dict) -> str | None:
    """The database a service lives on, when the service says so."""

    if item.get("databaseId"):
        return str(item["databaseId"])
    database = item.get("database")
    if isinstance(database, dict) and database.get("databaseId"):
        return str(database["databaseId"])
    return None


def matches(item: dict, arguments: argparse.Namespace, is_gateway: bool) -> bool:
    """True when the service is one the arguments ask for."""

    if arguments.name and item.get("name") != arguments.name:
        return False
    if arguments.database_id and not is_gateway and database_of(item) != arguments.database_id:
        return False
    if arguments.database_id and is_gateway and not arguments.name:
        return False
    return True


def find_services(arguments: argparse.Namespace, cloud_environment: dict[str, str]) -> list[dict]:
    """List every kind of service, and keep the ones the arguments ask for."""

    found = []
    for service in SERVICES:
        result = run_iris(["--json", service["command"], "service", "list"], cloud_environment)
        if result.returncode != 0:
            fail(f"Could not list the {service['label']} services:\n{result.stdout}{result.stderr}")
        for item in read_items(result.stdout):
            if not matches(item, arguments, service["command"] == "context-gateway"):
                continue
            service_id = first_value(item, service["id_fields"])
            if not service_id:
                print(f"! A {service['label']} named {item.get('name')} has no ID I can read, so it is skipped.")
                continue
            found.append({**service, "id": service_id, "name": item.get("name"), "database": database_of(item)})
    return found


def delete_gateway_upstreams(gateway_id: str, cloud_environment: dict[str, str]) -> bool:
    """A Gateway can only be deleted when it has no Upstreams, so delete those first. Returns True when none are left."""

    result = run_iris(["--json", "context-gateway", "--gateway-id", gateway_id, "upstream", "list"], cloud_environment)
    if result.returncode != 0:
        print(f"✗ Could not list the Upstreams of the Gateway:\n{result.stdout}{result.stderr}")
        return False

    for upstream in read_items(result.stdout):
        upstream_id = first_value(upstream, ["upstreamId", "id", "namespace"])
        if not upstream_id:
            print("✗ An Upstream has no ID I can read.")
            return False
        deleted = run_iris(["context-gateway", "--gateway-id", gateway_id, "upstream", "delete", upstream_id, "--yes"], cloud_environment)
        if deleted.returncode != 0:
            print(f"✗ Could not delete the Upstream {upstream_id}:\n{deleted.stdout}{deleted.stderr}")
            return False
        print(f"  deleted the Upstream {upstream_id}")
    return True


def delete_service(service: dict, cloud_environment: dict[str, str]) -> bool:
    """Delete one service. Returns True when it worked."""

    if service["command"] == "context-gateway" and not delete_gateway_upstreams(service["id"], cloud_environment):
        return False

    result = run_iris([service["command"], "service", "delete", service["id"], "--yes"], cloud_environment)
    if result.returncode != 0:
        print(f"✗ Could not delete the {service['label']} {service['name']} ({service['id']}):\n{result.stdout}{result.stderr}")
        return False
    print(f"✓ Deleted the {service['label']} {service['name']} ({service['id']})")
    return True


def main() -> None:
    """List the services that match, and delete them when you said --yes."""

    load_dotenv(ENV_FILE)
    arguments = read_arguments()

    if not arguments.name and not arguments.database_id:
        fail("Say which services to delete: pass --name, or --database-id, or both.")

    account_key = os.environ.get("REDIS_API_ACCOUNT_KEY")
    user_key = os.environ.get("REDIS_API_USER_KEY")
    if not account_key or not user_key:
        fail("Put REDIS_API_ACCOUNT_KEY and REDIS_API_USER_KEY in your .env (Redis Cloud console, Access Management, API Keys).")

    cloud_environment = {
        **os.environ,
        "REDIS_CLOUD_API_KEY": account_key,
        "REDIS_CLOUD_API_SECRET": user_key,
        "IRIS_CONFIG": str(CONFIG_FOLDER / "iris.toml"),
        "IRIS_PROFILE": "cloud",
    }

    services = find_services(arguments, cloud_environment)
    if not services:
        print("No Iris service matches. Nothing to delete.")
        return

    print("These services match:\n")
    for service in services:
        database = service["database"] or "-"
        print(f"  {service['label']:16s} {service['name']}   id {service['id']}   database {database}")

    if not arguments.yes:
        print("\nNothing was deleted. This cannot be undone: if these are the right ones, run it again with --yes.")
        return

    print("\nDeleting...")
    failed = 0
    for service in services:
        if not delete_service(service, cloud_environment):
            failed += 1

    print("\nThe keys of these services are not revoked: see `iris identity keys list`. Your .env still holds their old settings.")
    if failed:
        fail(f"{failed} service(s) could not be deleted. See above.")


main()
