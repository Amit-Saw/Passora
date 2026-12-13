import argparse
import getpass
import os
import sys

from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.core.database import create_engine_from_settings, create_session_factory
from app.modules.auth.exceptions import EmailAlreadyExists
from app.modules.auth.service import AdminProvisioningService
from app.modules.events.demo_seed import seed_demo_events, validate_seed_environment

PASSWORD_ENV_VAR = "PASSORA_ADMIN_PASSWORD"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="passora", description="Passora administrative commands.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    create_admin = subparsers.add_parser("create-admin", help="Provision an administrator account.")
    create_admin.add_argument("--name", required=True)
    create_admin.add_argument("--email", required=True)
    seed = subparsers.add_parser("seed-demo-events", help="Insert fictional demo events.")
    seed.add_argument(
        "--isolated-demo-deployment",
        action="store_true",
        help="Permit only the pinned, isolated Neon demo target.",
    )
    return parser


def resolve_password() -> str:
    """Read the password from approved environment configuration or securely prompt."""
    password = os.environ.get(PASSWORD_ENV_VAR)
    if password:
        return password
    return getpass.getpass("Administrator password: ")


def main(argv: list[str] | None = None, settings: Settings | None = None) -> int:
    args = build_parser().parse_args(argv)
    resolved_settings = settings or get_settings()
    if args.command == "seed-demo-events":
        try:
            validate_seed_environment(
                resolved_settings, allow_demo_deployment=args.isolated_demo_deployment
            )
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    engine = create_engine_from_settings(resolved_settings)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            if args.command == "seed-demo-events":
                try:
                    count = seed_demo_events(
                        session,
                        resolved_settings,
                        allow_demo_deployment=args.isolated_demo_deployment,
                    )
                except (ValueError, ValidationError, OSError) as error:
                    print(f"Error: {error}", file=sys.stderr)
                    return 1
                print(f"Inserted {count} fictional demo events (existing event codes unchanged).")
                return 0
            try:
                user = AdminProvisioningService(session).provision(
                    name=args.name, email=args.email, password=resolve_password()
                )
            except EmailAlreadyExists:
                print("Error: an account with this email already exists.", file=sys.stderr)
                return 1
            except ValidationError as error:
                for detail in error.errors():
                    print(f"Error: {detail['msg']}", file=sys.stderr)
                return 1
            print(f"Administrator {user.email} provisioned.")
            return 0
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
