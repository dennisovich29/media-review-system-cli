"""
Display helper functions for formatting output in CLI scripts.
Provides consistent formatting for reports, tables, and statistics.
"""


def print_section_header(title: str):
    """Print formatted section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}")


def print_user_info(user_data: dict):
    """Print user information."""
    print(f"\nUser: {user_data['name']}")
    print(f"Member Since: {user_data['member_since']}")
    print(f"Admin: {'Yes' if user_data['is_admin'] else 'No'}")
    print(f"Subscriptions: {', '.join(user_data['subscriptions']) if user_data['subscriptions'] else 'None'}")


def print_review_stats(stats: dict):
    """Print review statistics."""
    print_section_header("📊 REVIEW STATISTICS")
    
    print(f"\nTotal Reviews Written: {stats['total_reviews']}")
    if stats['total_reviews'] > 0:
        print(f"Average Rating Given: {stats['avg_rating_given']:.1f}/5.0")
        print(f"Rating Range: {stats['min_rating']} - {stats['max_rating']}")
        print(f"\nCommunity Feedback on Your Reviews:")
        print(f"  ↑ Upvotes Received: {stats['total_upvotes_received']}")
        print(f"  ↓ Downvotes Received: {stats['total_downvotes_received']}")
        print(f"  ✦ Net Credibility Score: {stats['net_credibility_score']}")
        
        if stats['net_credibility_score'] > 0:
            print(f"    → Your reviews are trusted by the community! 👍")
        elif stats['net_credibility_score'] < 0:
            print(f"    → Consider writing more detailed reviews to gain trust.")


def print_voting_stats(stats: dict):
    """Print voting statistics."""
    print_section_header("🗳️  VOTING ACTIVITY")
    
    print(f"\nTotal Votes Cast: {stats['total_votes_cast']}")
    if stats['total_votes_cast'] > 0:
        print(f"  ↑ Upvotes Given: {stats['upvotes_cast']}")
        print(f"  ↓ Downvotes Given: {stats['downvotes_cast']}")
        
        if stats['upvotes_cast'] > 0 and stats['downvotes_cast'] > 0:
            ratio = stats['upvotes_cast'] / stats['downvotes_cast']
            print(f"  Upvote/Downvote Ratio: {ratio:.2f}")


def print_media_type_breakdown(breakdown: list):
    """Print media type breakdown."""
    if not breakdown:
        return
    
    print_section_header("🎬 MEDIA TYPE BREAKDOWN")
    
    print(f"\n{'Type':<15} {'Reviews':<10}")
    print("-" * 25)
    for item in breakdown:
        print(f"{item['media_type'].capitalize():<15} {item['count']:<10}")


def print_recent_reviews(reviews: list):
    """Print recent reviews."""
    if not reviews:
        return
    
    print_section_header(f"📝 RECENT REVIEWS (Last {len(reviews)})")
    
    for i, review in enumerate(reviews, 1):
        print(f"\n{i}. {review['media_name']}")
        print(f"   Rating: {'⭐' * int(review['rating'])} ({review['rating']}/5.0)")
        print(f"   Comment: {review['comment'][:100]}{'...' if len(review['comment']) > 100 else ''}")
        print(f"   Date: {review['created_at']}")
        print(f"   Votes: ↑{review['upvotes']} ↓{review['downvotes']} (Net: {review['net_score']:+d})")


def print_recent_votes(votes: list):
    """Print recent votes cast."""
    if not votes:
        return
    
    print_section_header(f"🗳️  RECENT VOTES CAST (Last {len(votes)})")
    
    for i, vote in enumerate(votes, 1):
        vote_icon = "↑" if vote['vote_type'] == 'upvote' else "↓"
        print(f"\n{i}. {vote_icon} {vote['vote_type'].upper()} - {vote['media_name']}")
        print(f"   Review by: {vote['review_author']} (Rating: {vote['review_rating']}/5.0)")
        print(f"   Voted: {vote['voted_at']}")


def display_reviews(reviews):
    """Display a list of reviews with formatting."""
    if not reviews:
        print("No reviews found.")
        return
    
    print("\n" + "=" * 80)
    print(f"Found {len(reviews)} review(s):")
    print("=" * 80)
    
    for review in reviews:
        stars = "⭐" * int(review.rating)
        print(f"\n[Review #{review.id}] by {review.user_name}")
        print(f"Rating: {stars} ({review.rating}/5)")
        print(f"Comment: {review.comment}")
        print(f"Votes: ↑ {review.upvotes}  ↓ {review.downvotes}  │  Net Score: {review.net_score:+d}")
        print(f"Posted: {review.created_at}")


def display_review(review):
    """Display a single review with details."""
    print("\n" + "=" * 60)
    print(f"Review ID: {review.id}")
    print(f"Media: {review.media_name}")
    print(f"User: {review.user_name}")
    print(f"Rating: {'⭐' * int(review.rating)} ({review.rating}/5)")
    print(f"Comment: {review.comment}")
    print(f"Votes: ↑ {review.upvotes}  ↓ {review.downvotes}  (Net: {review.net_score:+d})")
    print("=" * 60)


def print_media_table(items):
    """Print media items in a formatted table with full details."""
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
