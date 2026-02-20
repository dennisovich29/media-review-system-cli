"""List users script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from factory.service_factory import ServiceFactory


def main():
    user_service = ServiceFactory.get_user_service()
    users = user_service.list_users()

    if not users:
        print("No users found.")
        return

    print(f"{'ID':<5} {'Name':<30} {'Subscriptions'}")
    print("-" * 70)
    for user in users:
        subs = ", ".join(user.subscriptions) if user.subscriptions else "-"
        print(f"{user.id:<5} {user.name:<30} {subs}")


if __name__ == "__main__":
    main()
