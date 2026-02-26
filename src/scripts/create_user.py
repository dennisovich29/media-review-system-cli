"""User creation script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry


def main():
    user_service = ServiceRegistry.get_user_service()

    # Get user name
    user_name = input("Enter user name: ").strip()

    if not user_name:
        print("✘ User name cannot be empty.")
        return

    # Get subscriptions
    subscriptions_input = input("Enter the genre you like to subscribe to (comma-separated, or press Enter for none): ").strip()
    subscriptions = [s.strip().lower() for s in subscriptions_input.split(",")] if subscriptions_input else []

    try:
        user = user_service.create_user(user_name, subscriptions)
        print(f"✔ User created: {user}")
    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
