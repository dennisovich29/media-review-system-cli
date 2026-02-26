"""View credibility-adjusted rating for a media item."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry


def main():
    review_service = ServiceRegistry.get_review_service()
    media_service = ServiceRegistry.get_media_service()

    # Ask for media name
    media_name = input("Enter media name to view rating: ").strip()

    if not media_name:
        print("✘ Media name cannot be empty.")
        return

    # Check if media exists
    media = media_service.search_by_title(media_name)
    if not media:
        print(f"✘ No media found matching '{media_name}'")
        return

    # Get credibility-adjusted rating
    stats = review_service.get_credibility_adjusted_rating(media_name)

    if stats["total_reviews"] == 0:
        print(f"✘ No reviews found for '{media_name}'")
        return

    print(f"\n{'='*60}")
    print(f"Rating Analysis for: {stats['media_name']}")
    print(f"{'='*60}")
    print(f"\nTotal Reviews: {stats['total_reviews']}")
    print(f"  ├─ Trusted by community (net_score > 0): {stats['positive_reviews']}")
    print(f"  ├─ Suspected fake/spam (net_score < 0): {stats['negative_reviews']}")
    print(f"  └─ Neutral (net_score = 0): {stats['neutral_reviews']}")
    print(f"\nTotal Votes:")
    print(f"  ├─ Upvotes: ↑ {stats['total_upvotes']}")
    print(f"  └─ Downvotes: ↓ {stats['total_downvotes']}")
    print(f"\n{'─'*60}")
    print(f"Simple Average (unweighted): {stats['simple_avg']:.2f}/5.0 ⭐")
    print(f"Weighted Average (by credibility): {stats['weighted_avg']:.2f}/5.0 ⭐")
    print(f"{'─'*60}")
    
    impact = stats['weighted_avg'] - stats['simple_avg']
    if abs(impact) > 0.01:
        print(f"\nCredibility Impact: {impact:+.2f} rating points")
        if impact > 0:
            print(f"└─ Community trust boosted the rating by {impact:.2f} points")
        else:
            print(f"└─ Fake/spam reviews lowered the rating by {abs(impact):.2f} points")
    else:
        print(f"\nCredibility Impact: Minimal (all reviews have similar trust)")
    
    print(f"{'='*60}\n")
    
    print("ℹ️  Formula: weighted_avg = Σ(rating × credibility) / Σ(credibility)")
    print("   where credibility = 1.0 + (net_score × 0.1)")
    print("   Trusted reviews (+votes) carry more weight; downvoted reviews carry less.\n")


if __name__ == "__main__":
    main()
