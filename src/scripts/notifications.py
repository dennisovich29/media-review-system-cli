"""Get notifications script (Observer Pattern)."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.notification_service import NotificationService
from utils.input_helpers import prompt_and_validate_user


def main():
    notification_service = NotificationService()

    # Ask for username
    user = prompt_and_validate_user("Enter username to get notifications: ")
    if not user:
        return

    print()  # Add blank line

    # Ask if they want unread only
    unread_input = input("Show only unread notifications? (y/n, default=n): ").strip().lower()
    unread_only = unread_input == "y"

    try:
        notifications = notification_service.get_user_notifications(user.name, unread_only)

        if not notifications:
            status = "unread" if unread_only else ""
            print(f"No {status} notifications for {user.user_name}".strip())
            return

        print(f"\n{'='*80}")
        print(f"Notifications for {user.user_name} {'(unread only)' if unread_only else ''}")
        print(f"{'='*80}")

        for notif in notifications:
            status = "📬" if not notif["is_read"] else "✅"
            print(f"\n{status} [{notif['id']}] {notif['message']}")
            print(f"   Media: {notif['media_name']}")
            print(f"   Time: {notif['created_at']}")

        print(f"\n{'='*80}")
        print(f"Total: {len(notifications)} notification(s)")

        # Ask to mark as read
        mark_read_input = input("\nMark all as read? (y/n, default=n): ").strip().lower()
        if mark_read_input == "y":
            count = notification_service.mark_as_read(user.user_name)
            print(f"✔ Marked {count} notification(s) as read")

    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
