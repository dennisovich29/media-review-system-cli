"""Review creation script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.review_service import ReviewService
from services.media_service import MediaService
from services.notification_service import NotificationService
from utils.input_helpers import prompt_and_validate_user


def main():
    notification_service = NotificationService()
    review_service = ReviewService(notification_service=notification_service)
    media_service = MediaService()

    # Ask who is reviewing
    user = prompt_and_validate_user("Who is reviewing? Enter username: ")
    if not user:
        return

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
        review = review_service.add_review(media_name, user.user_name, rating, comment)
        print(f"✔ Review added: {review}")
    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
