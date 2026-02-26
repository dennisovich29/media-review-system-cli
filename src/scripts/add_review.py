"""Review creation script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry
from utils.input_helpers import prompt_and_validate_user


def main():
    review_service = ServiceRegistry.get_review_service()
    media_service = ServiceRegistry.get_media_service()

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
        print(f"Media '{media_name}' not found.")
        create = input("Would you like to create it? (y/n): ").strip().lower()
        
        if create != 'y':
            print("✘ Review cancelled.")
            return
        
        # Prompt for media type
        print("\nAvailable media types: movie, song, webshow")
        media_type = input("Enter media type: ").strip().lower()
        
        if media_type not in ['movie', 'song', 'webshow']:
            print(f"✘ Invalid media type. Must be: movie, song, or webshow.")
            return
        
        # Prompt for genre
        genre = input("Enter genre: ").strip()
        if not genre:
            print("✘ Genre cannot be empty.")
            return
        
        year = input ("Enter release year (optional): ").strip()
        if year:
            try:
                year = int(year)
            except ValueError:
                print("✘ Invalid year. Must be a number.")
                return
        else:
            year = None

        # Prompt for media-specific details
        kwargs = {}
        if media_type == 'movie':
            director = input("Enter director (optional): ").strip()
            studio = input("Enter studio (optional): ").strip()
            if director:
                kwargs['creator'] = director
            if studio:
                kwargs['studio'] = studio
        elif media_type == 'song':
            artist = input("Enter artist (optional): ").strip()
            album = input("Enter album (optional): ").strip()
            if artist:
                kwargs['creator'] = artist
            if album:
                kwargs['album'] = album
        elif media_type == 'webshow':
            creator = input("Enter creator (optional): ").strip()
            platform = input("Enter platform (optional): ").strip()
            if creator:
                kwargs['creator'] = creator
            if platform:
                kwargs['studio'] = platform
        
        # Create the media
        try:
            media = media_service.add_media(media_type, media_name, genre, year, **kwargs)
            print(f"✔ Media created: {media}")
        except Exception as e:
            print(f"✘ Failed to create media: {e}")
            return
    else:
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
        review = review_service.add_review(media_name, user.name, rating, comment)
        print(f"✔ Review added: {review}")
    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
