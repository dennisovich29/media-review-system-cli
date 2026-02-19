"""Bulk review creation from CSV file with threading option."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.review_service import ReviewService
from services.user_service import UserService


def main():
    review_service = ReviewService()
    user_service = UserService()

    # Ask who is reviewing
    user_name = input("Who is reviewing multiple items? Enter username: ").strip()

    if not user_name:
        print("✘ Username cannot be empty.")
        return

    # Verify user exists
    user = user_service.get_user_by_name(user_name)
    if not user:
        print(f"✘ User '{user_name}' not found. Create user first.")
        return

    print(f"✔ User found: ID={user.id}, Name={user.name}\n")

    # Ask for file name
    file_name = input("Enter CSV file name (with path): ").strip()

    if not file_name:
        print("✘ File name cannot be empty.")
        return

    # Ask for processing method
    method_input = input("Use multithreading? (y/n, default=y): ").strip().lower()
    use_threading = method_input != "n"

    # Ask for max workers if threading
    max_workers = 4
    if use_threading:
        workers_input = input("Max worker threads (default=4): ").strip()
        try:
            max_workers = int(workers_input) if workers_input else 4
        except ValueError:
            max_workers = 4

    try:
        print(f"\n{'='*60}")
        print(f"Processing mode: {'Multithreaded (' + str(max_workers) + ' workers)' if use_threading else 'Sequential'}")
        print(f"{'='*60}\n")

        reviews = review_service.bulk_review_from_file(
            file_name,
            user_name,
            use_threading=use_threading,
            max_workers=max_workers,
        )

        print(f"\n✔ {len(reviews)} review(s) added from '{file_name}':")
        for r in reviews:
            print(f"   • {r.media_name} — {r.rating}/5 — {r.comment}")
    except FileNotFoundError:
        print(f"✘ File not found: {file_name}")
    except Exception as e:
        print(f"✘ Error: {e}")


if __name__ == "__main__":
    main()
