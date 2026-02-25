"""Media Review System entrypoint.

Supports command-line flags to run specific scripts directly.
"""

import sys
import os
import argparse

# Reconfigure stdout to UTF-8 so emoji output works on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(__file__))


from scripts import (
    generate_fake_data,
    create_user,
    add_review,
    bulk_review,
    view_reviews,
    vote_review,
    media_rating,
    search,
    recommend,
    notifications,
    top_rated,
    list_users,
    list_media,
    user_activity,
)


def print_help():
    """Print available commands and usage."""
    print("\n" + "="*70)
    print("📝 Media Review System - CLI")
    print("="*70)
    print("\nUsage:")
    print("  uv run python src/main.py [--flag]")
    print("\nAvailable flags:")
    print("  --create-user       Create a new user")
    print("  --list              List all media (with Redis cache)")
    print("  --add-review        Add a single review")
    print("  --bulk-review       Bulk import reviews from CSV")
    print("  --view-reviews      View reviews for a media item")
    print("  --vote              Vote on a review (upvote/downvote)")
    print("  --media-rating      View credibility-adjusted rating")
    print("  --search            Search for media by title")
    print("  --recommend         Get personalized recommendations")
    print("  --top-rated         View top-rated media")
    print("  --notifications     View user notifications")
    print("  --user-activity     View your activity report")
    print("  --list-users        List all users")
    print("  --generate-data     Generate fake data (default on first run)")
    print("  --help, -h          Show this help message")
    print("\nExamples:")
    print("  uv run python src/main.py --add-review")
    print("  uv run python src/main.py --vote")
    print("  uv run python src/main.py --recommend")
    print("="*70 + "\n")


def main():

    print("Welcome to the Media Review System CLI!")
    parser = argparse.ArgumentParser(
        description="Media Review System CLI",
        add_help=False  # We'll handle help ourselves
    )
    
    # Define all flags
    parser.add_argument("--create-user", action="store_true", help="Create a new user")
    parser.add_argument("--list", action="store_true", help="List all media")
    parser.add_argument("--add-review", action="store_true", help="Add a single review")
    parser.add_argument("--bulk-review", action="store_true", help="Bulk import reviews from CSV")
    parser.add_argument("--view-reviews", action="store_true", help="View reviews for a media item")
    parser.add_argument("--vote", action="store_true", help="Vote on a review")
    parser.add_argument("--media-rating", action="store_true", help="View credibility-adjusted rating")
    parser.add_argument("--search", action="store_true", help="Search for media by title")
    parser.add_argument("--recommend", action="store_true", help="Get personalized recommendations")
    parser.add_argument("--top-rated", action="store_true", help="View top-rated media")
    parser.add_argument("--notifications", action="store_true", help="View user notifications")
    parser.add_argument("--user-activity", action="store_true", help="View user activity report")
    parser.add_argument("--list-users", action="store_true", help="List all users")
    parser.add_argument("--generate-data", action="store_true", help="Generate fake data")
    parser.add_argument("--help", "-h", action="store_true", help="Show help message")
    
    args = parser.parse_args()
    
    # Show help if requested or no flags provided
    if args.help or not any(vars(args).values()):
        print_help()
        return
    
    # Map flags to script functions
    if args.create_user:
        create_user.main()
    elif args.list:
        list_media.main()
    elif args.add_review:
        add_review.main()
    elif args.bulk_review:
        bulk_review.main()
    elif args.view_reviews:
        view_reviews.main()
    elif args.vote:
        vote_review.main()
    elif args.media_rating:
        media_rating.main()
    elif args.search:
        search.main()
    elif args.recommend:
        recommend.main()
    elif args.top_rated:
        top_rated.main()
    elif args.notifications:
        notifications.main()
    elif args.user_activity:
        user_activity.main()
    elif args.list_users:
        list_users.main()
    elif args.generate_data:
        generate_fake_data.main()


if __name__ == "__main__":
    main()
