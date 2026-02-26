"""Vote on reviews to help identify fake or helpful reviews."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry
from utils.input_helpers import prompt_and_validate_user
from utils.display_helpers import display_review


def main():
    review_service = ServiceRegistry.get_review_service()
    vote_service = ServiceRegistry.get_vote_service()
    user_service = ServiceRegistry.get_user_service()

    # Get voter
    user = prompt_and_validate_user("Enter your username: ")
    if not user:
        return

    print()

    # Check if user is admin (admins can't vote)
    if user.name.lower() == "admin":
        print("✘ Admins cannot vote on reviews")
        return

    # Get review ID
    review_id_input = input("Enter review ID to vote on: ").strip()
    if not review_id_input:
        print("✘ Review ID cannot be empty")
        return

    try:
        review_id = int(review_id_input)
    except ValueError:
        print("✘ Invalid review ID")
        return

    # Get the review
    review = review_service.get_review_by_id(review_id)
    if not review:
        print(f"✘ Review with ID {review_id} not found")
        return

    # Display the review
    display_review(review)

    # Ask for vote type
    print("\nVote options:")
    print("  [u] Upvote (helpful/genuine review)")
    print("  [d] Downvote (fake/spam review)")
    print("  [c] Cancel")
    
    choice = input("\nYour choice: ").strip().lower()

    if choice == "c":
        print("Vote cancelled")
        return
    elif choice == "u":
        result = vote_service.upvote_review(review_id, user.name)
    elif choice == "d":
        result = vote_service.downvote_review(review_id, user.name)
    else:
        print("✘ Invalid choice")
        return

    # Display result
    if result["success"]:
        print(f"\n✔ {result['message']}")
        print(f"Updated votes: ↑ {result['upvotes']}  ↓ {result['downvotes']}  (Net: {result['net_score']:+d})")
    else:
        print(f"\n✘ {result['message']}")


if __name__ == "__main__":
    main()
