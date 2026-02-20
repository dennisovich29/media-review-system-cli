"""View user activity report - shows reviews, votes, and statistics."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from factory.report_factory import ReportFactory
from utils.input_helpers import prompt_and_validate_user
from utils.display_helpers import (
    print_section_header,
    print_user_info,
    print_review_stats,
    print_voting_stats,
    print_media_type_breakdown,
    print_recent_reviews,
    print_recent_votes
)


def main():
    print("\n" + "=" * 70)
    print("  USER ACTIVITY REPORT")
    print("=" * 70)
    
    # Get user
    user = prompt_and_validate_user("Enter username to view activity: ")
    if not user:
        return
    
    # Generate report
    print("\n⏳ Generating activity report...")
    report = ReportFactory.generate_user_activity_report(user.name)
    
    if not report:
        print(f"✘ Could not generate report for user '{user.name}'")
        return
    
    # Display report sections
    print_user_info(report['user'])
    print_review_stats(report['review_stats'])
    print_voting_stats(report['voting_stats'])
    print_media_type_breakdown(report['media_type_breakdown'])
    print_recent_reviews(report['recent_reviews'])
    print_recent_votes(report['recent_votes_cast'])
    
    # Summary
    print_section_header("✅ REPORT COMPLETE")
    print(f"\nTotal Activity Points:")
    print(f"  • {report['review_stats']['total_reviews']} reviews written")
    print(f"  • {report['voting_stats']['total_votes_cast']} votes cast")
    print(f"  • {report['review_stats']['net_credibility_score']:+d} credibility score")
    print()


if __name__ == "__main__":
    main()
