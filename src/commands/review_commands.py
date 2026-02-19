from services.review_service import ReviewService
from services.media_service import MediaService


def register_review_commands(*_a, **_kw):
    pass


def handle_review(args, review_service: ReviewService, media_service: MediaService):
    media_name = args.review[0]
    rating = float(args.review[1])
    comment = args.review[2]
    user_name = args.user

    # Validate media exists
    media = media_service.get_media_by_name(media_name)
    if not media:
        print(f"✘ Media '{media_name}' not found. Use --list to see available media.")
        return

    if not user_name:
        print("✘ Please provide --user <username> when adding a review.")
        return

    try:
        review = review_service.add_review(media_name, user_name, rating, comment)
        print(f"✔ Review added: {review}")
    except ValueError as e:
        print(f"✘ {e}")


def handle_bulk_review(args, review_service: ReviewService, media_service: MediaService):
    file_path = args.bulk_review
    user_name = args.user

    if not user_name:
        print("✘ Please provide --user <username> when adding bulk reviews.")
        return

    try:
        reviews = review_service.bulk_review_from_file(file_path, user_name)
        print(f"✔ {len(reviews)} review(s) added from '{file_path}':")
        for r in reviews:
            print(f"   • {r.media_name} — {r.rating}/5 — {r.comment}")
    except FileNotFoundError:
        print(f"✘ File not found: {file_path}")
    except Exception as e:
        print(f"✘ Error: {e}")


def handle_top_rated(review_service: ReviewService):
    top = review_service.get_top_rated()
    if not top:
        print("No reviews yet.")
        return
    print(f"{'Rank':<6} {'Media':<30} {'Avg Rating'}")
    print("-" * 50)
    for i, (name, avg) in enumerate(top, 1):
        print(f"{i:<6} {name:<30} {avg}")
