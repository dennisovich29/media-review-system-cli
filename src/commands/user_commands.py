import argparse
from services.user_service import UserService


def register_user_commands(subparsers: argparse._SubParsersAction, user_service: UserService):
    """Not used with the flat-flag approach — see main.py for flag handling."""
    pass


def handle_create_user(args, user_service: UserService):
    name = args.create_user
    subs = [s.strip().lower() for s in args.subscribe.split(",")] if args.subscribe else []
    try:
        user = user_service.create_user(name, subs)
        print(f"✔ User created: {user}")
    except ValueError as e:
        print(f"✘ {e}")


def handle_list_users(user_service: UserService):
    users = user_service.list_users()
    if not users:
        print("No users found.")
        return
    print(f"{'ID':<5} {'Name':<20} {'Subscriptions'}")
    print("-" * 55)
    for u in users:
        print(f"{u.id:<5} {u.name:<20} {', '.join(u.subscriptions) or '-'}")
