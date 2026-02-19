"""
Media Review CLI
================
Usage (run from the src/ directory):

  python main.py --create-user <name> [--subscribe "genre1,genre2"]
  python main.py --users
  python main.py --list [--type movie|song|webshow]
  python main.py --add-movie  <name> <genre> [--creator X] [--studio X] [--release-year N]
  python main.py --add-song   <name> <genre> [--creator X] [--studio X] [--release-year N]
  python main.py --add-webshow <name> <genre> [--creator X] [--studio X] [--release-year N] [--seasons N]
  python main.py --review <media_name> <rating> <comment> --user <username>
  python main.py --bulk-review <file_name> --user <username>
  python main.py --search <title>
  python main.py --top-rated
  python main.py --recommend <username>
  python main.py --notification <media_name>
"""

import argparse
import sys
import os

# Make sure 'src/' is on the path so bare imports like `models.*` resolve.
sys.path.insert(0, os.path.dirname(__file__))

from services.user_service import UserService
from services.media_service import MediaService
from services.review_service import ReviewService
from services.recommendation_service import RecommendationService
from services.notification_service import NotificationService
from services.cache_service import CacheService

from commands.user_commands import handle_create_user, handle_list_users
from commands.media_commands import handle_list_media, handle_search
from commands.review_commands import handle_review, handle_bulk_review, handle_top_rated
from commands.recommendation_commands import handle_recommend
from commands.notification_commands import handle_notification, handle_notifications, handle_mark_read


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="media_review.py",
        description="Media Review System CLI",
    )

    # ── User commands ────────────────────────────────────────────
    parser.add_argument(
        "--create-user",
        metavar="NAME",
        help="Create a new user with the given name.",
    )
    parser.add_argument(
        "--subscribe",
        metavar="GENRES",
        help='Comma-separated genres to subscribe to (used with --create-user). E.g. "action,comedy"',
    )
    parser.add_argument(
        "--users",
        action="store_true",
        help="List all users.",
    )

    # ── Media commands ───────────────────────────────────────────
    parser.add_argument(
        "--list",
        action="store_true",
        help="View all media. Optionally filter with --type.",
    )
    parser.add_argument(
        "--type",
        metavar="TYPE",
        choices=["movie", "song", "webshow"],
        help="Filter --list by media type: movie, song, webshow.",
    )
    parser.add_argument(
        "--add-movie",
        nargs=2,
        metavar=("NAME", "GENRE"),
        help='Add a movie.  E.g. --add-movie Inception scifi --creator Nolan --studio "Warner Bros" --release-year 2010',
    )
    parser.add_argument(
        "--add-song",
        nargs=2,
        metavar=("NAME", "GENRE"),
        help='Add a song.  E.g. --add-song "Bohemian Rhapsody" rock --creator Queen --studio "A Night at the Opera" --release-year 1975',
    )
    parser.add_argument(
        "--add-webshow",
        nargs=2,
        metavar=("NAME", "GENRE"),
        help='Add a web show.  E.g. --add-webshow "Stranger Things" scifi --creator "Duffer Brothers" --studio Netflix --release-year 2016 --seasons 4',
    )
    # atomic optional flags (shared across all types)
    parser.add_argument("--creator", metavar="X", default="", help="Creator: director (movie), artist (song), showrunner (webshow).")
    parser.add_argument("--studio", metavar="X", default="", help="Studio: production house (movie), album (song), platform (webshow).")
    parser.add_argument("--release-year", metavar="Y", type=int, default=0, help="Release / premiere year.")
    parser.add_argument("--seasons", metavar="N", type=int, default=0, help="Number of seasons (webshow).")
    parser.add_argument(
        "--search",
        metavar="TITLE",
        help="Search media by title.",
    )

    # ── Review commands ──────────────────────────────────────────
    parser.add_argument(
        "--review",
        nargs=3,
        metavar=("MEDIA_NAME", "RATING", "COMMENT"),
        help='Add a review. E.g. --review Inception 5 "Amazing movie"',
    )
    parser.add_argument(
        "--bulk-review",
        metavar="FILE",
        help="Add multiple reviews from a CSV file (media_name, rating, comment).",
    )
    parser.add_argument(
        "--user",
        metavar="USERNAME",
        help="Username for review operations (used with --review / --bulk-review).",
    )
    parser.add_argument(
        "--top-rated",
        action="store_true",
        help="Show top-rated media.",
    )

    # ── Recommendation / notification ────────────────────────────
    parser.add_argument(
        "--recommend",
        metavar="USERNAME",
        help="Get recommendations for a user (global trending + subscribed genres).",
    )
    parser.add_argument(
        "--notification",
        metavar="MEDIA_NAME",
        help="[Legacy] Get review notifications for a media item.",
    )
    parser.add_argument(
        "--notifications",
        metavar="USERNAME",
        help="Get notifications for a user (Observer Pattern).",
    )
    parser.add_argument(
        "--unread",
        action="store_true",
        help="Show only unread notifications (used with --notifications).",
    )
    parser.add_argument(
        "--mark-read",
        metavar="USERNAME",
        help="Mark all notifications as read for a user.",
    )
    parser.add_argument(
        "--notification-id",
        metavar="ID",
        type=int,
        help="Mark specific notification as read (used with --mark-read).",
    )
    parser.add_argument(
        "--refresh-cache",
        action="store_true",
        help="Manually refresh recommendation caches.",
    )

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    # ── Bootstrap services ───────────────────────────────────────
    user_service = UserService()
    media_service = MediaService()
    notification_service = NotificationService()
    cache_service = CacheService()
    review_service = ReviewService(
        notification_service=notification_service,
        cache_service=cache_service
    )
    recommendation_service = RecommendationService(user_service, cache_service)

    # ── Route to the right handler ───────────────────────────────
    if args.create_user:
        handle_create_user(args, user_service)

    elif args.users:
        handle_list_users(user_service)

    elif args.list:
        handle_list_media(args, media_service)

    elif args.add_movie:
        name, genre = args.add_movie
        try:
            media = media_service.add_media(
                "movie", name, genre,
                creator=args.creator, studio=args.studio,
                release_year=args.release_year,
            )
            print(f"✔ Movie added: {media}")
        except ValueError as e:
            print(f"✘ {e}")

    elif args.add_song:
        name, genre = args.add_song
        try:
            media = media_service.add_media(
                "song", name, genre,
                creator=args.creator, studio=args.studio,
                release_year=args.release_year,
            )
            print(f"✔ Song added: {media}")
        except ValueError as e:
            print(f"✘ {e}")

    elif args.add_webshow:
        name, genre = args.add_webshow
        try:
            media = media_service.add_media(
                "webshow", name, genre,
                creator=args.creator, studio=args.studio,
                release_year=args.release_year, seasons=args.seasons,
            )
            print(f"✔ Web Show added: {media}")
        except ValueError as e:
            print(f"✘ {e}")

    elif args.search:
        handle_search(args, media_service)

    elif args.review:
        handle_review(args, review_service, media_service)

    elif args.bulk_review:
        handle_bulk_review(args, review_service, media_service)

    elif args.top_rated:
        handle_top_rated(review_service)

    elif args.recommend:
        handle_recommend(args, recommendation_service)

    elif args.notification:
        handle_notification(args, notification_service)

    elif args.notifications:
        services = {"notification_service": notification_service}
        handle_notifications(args, services)

    elif args.mark_read:
        services = {"notification_service": notification_service}
        handle_mark_read(args, services)

    elif args.refresh_cache:
        refreshed, message = cache_service.ensure_cache_fresh("all")
        if refreshed:
            print(f"✔ {message}")
        else:
            print("✔ Cache is already fresh")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
