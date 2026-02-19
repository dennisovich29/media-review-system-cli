"""Search by title script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.media_service import MediaService


def _print_media_table(items):
    if not items:
        print("No media found.")
        return
    hdr = (
        f"{'ID':<5} {'Type':<10} {'Name':<28} {'Genre':<12} "
        f"{'Creator':<22} {'Studio/Album':<22} {'Year':<6} {'Seasons'}"
    )
    print(hdr)
    print("-" * len(hdr))
    for m in items:
        seasons_str = str(m.seasons) if m.seasons else "-"
        year_str = str(m.release_year) if m.release_year else "-"
        print(
            f"{m.id:<5} {m.media_type:<10} {m.name:<28} {m.genre:<12} "
            f"{(m.creator or '-'):<22} {(m.studio or '-'):<22} "
            f"{year_str:<6} {seasons_str}"
        )


def main():
    media_service = MediaService()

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
