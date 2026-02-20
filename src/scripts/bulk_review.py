"""Bulk review creation from CSV file with threading option."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from factory.service_factory import ServiceFactory
from utils.input_helpers import prompt_and_validate_user


def main():
    review_service = ServiceFactory.get_review_service()

    # Ask who is reviewing
    user = prompt_and_validate_user("Who is reviewing multiple items? Enter username: ")
    if not user:
        return

    print()  # Add blank line after user validation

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
        print(f"Processing mode: {'Multithreaded (' + str(max_workers) + ' workers)' if use_threading else 'Asyncio'}")
        print(f"{'='*60}\n")

        reviews = review_service.bulk_review_from_file(
            file_name,
            user.name,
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
