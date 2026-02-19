from services.recommendation_service import RecommendationService


def register_recommendation_commands(*_a, **_kw):
    pass


def handle_recommend(args, recommendation_service: RecommendationService):
    user_name = args.recommend
    try:
        recs = recommendation_service.get_recommendations(user_name)
        if not recs:
            print("No recommendations available yet. Add more reviews!")
            return
        print(f"Recommendations for '{user_name}':\n")
        print(f"{'#':<4} {'Media':<30} {'Genre':<15} {'Avg':<6} {'Source'}")
        print("-" * 70)
        for i, r in enumerate(recs, 1):
            print(
                f"{i:<4} {r['name']:<30} {r['genre']:<15} "
                f"{r['avg_rating']:<6} {r['source']}"
            )
    except ValueError as e:
        print(f"✘ {e}")
