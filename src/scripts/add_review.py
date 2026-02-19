"""Review creation script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.review_service import ReviewService
from services.media_service import MediaService
from services.user_service import UserService
from services.notification_service import NotificationService


def main():
    notification_service = NotificationService()
    review_service = ReviewService(notification_service=notification_service)
    media_service = MediaService()
    user_service = UserService()

    # Ask who is reviewing
    user_name = input("Who is reviewing? Enter username: ").strip()

    if not user_name:
        print("✘ Username cannot be empty.")
        return

    # Verify user exists
    user = user_service.get_user_by_name(user_name)
    if not user:
        print(f"✘ User '{user_name}' not found. Create user first.")
        return

    print(f"✔ User found: ID={user.id}, Name={user.name}")

    # Ask which media
    media_name = input("What media are you reviewing? Enter media name: ").strip()

    if not media_name:
        print("✘ Media name cannot be empty.")
        return

    # Verify media exists
    media = media_service.get_media_by_name(media_name)
    if not media:
        print(f"✘ Media '{media_name}' not found.")
        return

    print(f"✔ Found: {media}")

    # Ask for rating
    while True:
        try:
            rating = float(input("Enter rating (1-5): ").strip())
            if 1 <= rating <= 5:
                break
            print("✘ Rating must be between 1 and 5.")
        except ValueError:
            print("✘ Invalid rating. Please enter a number.")

    # Ask for comment
    comment = input("Enter your comment: ").strip()

    if not comment:
        print("✘ Comment cannot be empty.")
        return

    try:
        review = review_service.add_review(media_name, user_name, rating, comment)
        print(f"✔ Review added: {review}")
    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
