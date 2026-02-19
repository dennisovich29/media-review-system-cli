"""Get notifications script (Observer Pattern)."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.notification_service import NotificationService
from services.user_service import UserService


def main():
    user_service = UserService()
    notification_service = NotificationService()

    # Ask for username
    user_name = input("Enter username to get notifications: ").strip()

    if not user_name:
        print("✘ Username cannot be empty.")
        return

    # Verify user exists
    user = user_service.get_user_by_name(user_name)
    if not user:
        print(f"✘ User '{user_name}' not found.")
        return

    print(f"✔ User found: ID={user.id}, Name={user.name}\n")

    # Ask if they want unread only
    unread_input = input("Show only unread notifications? (y/n, default=n): ").strip().lower()
    unread_only = unread_input == "y"

    try:
        notifications = notification_service.get_user_notifications(user_name, unread_only)

        if not notifications:
            status = "unread" if unread_only else ""
            print(f"No {status} notifications for {user_name}".strip())
            return

        print(f"\n{'='*80}")
        print(f"Notifications for {user_name} {'(unread only)' if unread_only else ''}")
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
            count = notification_service.mark_as_read(user_name)
            print(f"✔ Marked {count} notification(s) as read")

    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
