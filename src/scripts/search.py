"""Search by title script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry
from utils.display_helpers import print_media_table as _print_media_table


def main():
    media_service = ServiceRegistry.get_media_service()

    # Ask for title
    title = input("Enter media title to search: ").strip()

    if not title:
        print("✘ Title cannot be empty.")
        return

    results = media_service.search_by_title(title)

    if not results:
        print(f"✘ No media matching '{title}'.")
        return

    print(f"\n✔ Found {len(results)} result(s):\n")
    _print_media_table(results)


if __name__ == "__main__":
    main()
