"""Report service for generating user activity and analytics reports."""
from typing import Dict, List, Any
from database.database_op import get_connection


class ReportService:
    """Service for generating various reports and analytics."""
    
    def get_user_activity_report(self, user_name: str) -> Dict[str, Any]:
        """
        Generate comprehensive activity report for a user.
        
        Args:
            user_name: Username to generate report for
            
        Returns:
            Dictionary containing user activity data
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Get user info
        cur.execute("""
            SELECT id, name
            FROM users
            WHERE LOWER(name) = LOWER(?)
        """, (user_name,))
        user_row = cur.fetchone()
        
        if not user_row:
            conn.close()
            return None
        
        user_id = user_row['id']
        name = user_row['name']
        
        # Get user subscriptions
        cur.execute("""
            SELECT genre
            FROM user_subscriptions
            WHERE user_id = ?
        """, (user_id,))
        subscriptions = [row['genre'] for row in cur.fetchall()]
        
        # Get review statistics
        cur.execute("""
            SELECT 
                COUNT(*) as total_reviews,
                AVG(rating) as avg_rating_given,
                MIN(rating) as min_rating,
                MAX(rating) as max_rating,
                SUM(upvotes) as total_upvotes_received,
                SUM(downvotes) as total_downvotes_received,
                SUM(upvotes - downvotes) as net_score
            FROM reviews
            WHERE LOWER(user_name) = LOWER(?)
        """, (user_name,))
        review_stats = cur.fetchone()
        
        # Get all reviews with details
        cur.execute("""
            SELECT 
                r.id,
                r.media_name,
                r.rating,
                r.comment,
                r.created_at,
                r.upvotes,
                r.downvotes,
                (r.upvotes - r.downvotes) as net_score
            FROM reviews r
            WHERE LOWER(r.user_name) = LOWER(?)
            ORDER BY r.created_at DESC
        """, (user_name,))
        reviews = cur.fetchall()
        
        # Get voting activity (votes cast by user)
        cur.execute("""
            SELECT 
                COUNT(*) as total_votes_cast,
                SUM(CASE WHEN vote_type = 'upvote' THEN 1 ELSE 0 END) as upvotes_cast,
                SUM(CASE WHEN vote_type = 'downvote' THEN 1 ELSE 0 END) as downvotes_cast
            FROM review_votes
            WHERE LOWER(user_name) = LOWER(?)
        """, (user_name,))
        vote_stats = cur.fetchone()
        
        # Get recent votes cast by user
        cur.execute("""
            SELECT 
                rv.review_id,
                rv.vote_type,
                rv.voted_at,
                r.media_name,
                r.user_name as review_author,
                r.rating AS review_rating
            FROM review_votes rv
            JOIN reviews r ON rv.review_id = r.id
            WHERE LOWER(rv.user_name) = LOWER(?)
            ORDER BY rv.voted_at DESC
            LIMIT 20
        """, (user_name,))
        votes_cast = cur.fetchall()
        
        # Get media types reviewed
        cur.execute("""
            SELECT 
                m.media_type,
                COUNT(*) as count
            FROM reviews r
            JOIN (
                SELECT name, 'movie' AS media_type FROM movies
                UNION ALL
                SELECT name, 'song' AS media_type FROM songs
                UNION ALL
                SELECT name, 'webshow' AS media_type FROM webshows
            ) m ON LOWER(r.media_name) = LOWER(m.name)
            WHERE LOWER(r.user_name) = LOWER(?)
            GROUP BY m.media_type
            ORDER BY count DESC
        """, (user_name,))
        media_type_breakdown = cur.fetchall()
        
        conn.close()
        
        # Build report
        report = {
            'user': {
                'id': user_id,
                'name': name,
                'subscriptions': subscriptions,
                'is_admin': False,
                'member_since': 'N/A'
            },
            'review_stats': {
                'total_reviews': review_stats['total_reviews'] or 0,
                'avg_rating_given': round(float(review_stats['avg_rating_given']), 2) if review_stats['avg_rating_given'] else 0.0,
                'min_rating': review_stats['min_rating'],
                'max_rating': review_stats['max_rating'],
                'total_upvotes_received': review_stats['total_upvotes_received'] or 0,
                'total_downvotes_received': review_stats['total_downvotes_received'] or 0,
                'net_credibility_score': review_stats['net_score'] or 0
            },
            'voting_stats': {
                'total_votes_cast': vote_stats['total_votes_cast'] or 0,
                'upvotes_cast': vote_stats['upvotes_cast'] or 0,
                'downvotes_cast': vote_stats['downvotes_cast'] or 0
            },
            'media_type_breakdown': [
                {'media_type': row['media_type'], 'count': row['count']} 
                for row in media_type_breakdown
            ],
            'recent_reviews': [
                {
                    'id': row['id'],
                    'media_name': row['media_name'],
                    'rating': row['rating'],
                    'comment': row['comment'],
                    'created_at': row['created_at'],
                    'upvotes': row['upvotes'],
                    'downvotes': row['downvotes'],
                    'net_score': row['net_score']
                }
                for row in reviews[:10]
            ],
            'recent_votes_cast': [
                {
                    'review_id': row['review_id'],
                    'vote_type': row['vote_type'],
                    'voted_at': row['voted_at'],
                    'media_name': row['media_name'],
                    'review_author': row['review_author'],
                    'review_rating': row.get('review_rating') if hasattr(row, 'get') else row['review_rating']
                }
                for row in votes_cast
            ]
        }
        
        return report
    
    def get_user_reviews(self, user_name: str, limit: int = None) -> List[Dict[str, Any]]:
        """
        Get all reviews by a user.
        
        Args:
            user_name: Username to get reviews for
            limit: Maximum number of reviews to return
            
        Returns:
            List of review dictionaries
        """
        conn = get_connection()
        cur = conn.cursor()
        
        query = """
            SELECT 
                r.id,
                r.media_name,
                r.rating,
                r.comment,
                r.created_at,
                r.upvotes,
                r.downvotes,
                (r.upvotes - r.downvotes) as net_score
            FROM reviews r
            WHERE LOWER(r.user_name) = LOWER(?)
            ORDER BY r.created_at DESC
        """
        params = [user_name]
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        cur.execute(query, params)
        reviews = cur.fetchall()
        
        conn.close()
        
        return [
            {
                'id': row['id'],
                'media_name': row['media_name'],
                'rating': row['rating'],
                'comment': row['comment'],
                'created_at': row['created_at'],
                'upvotes': row['upvotes'],
                'downvotes': row['downvotes'],
                'net_score': row['net_score']
            }
            for row in reviews
        ]
    
    def get_user_votes(self, user_name: str, limit: int = None) -> List[Dict[str, Any]]:
        """
        Get all votes cast by a user.
        
        Args:
            user_name: Username to get votes for
            limit: Maximum number of votes to return
            
        Returns:
            List of vote dictionaries
        """
        conn = get_connection()
        cur = conn.cursor()
        
        query = """
            SELECT 
                rv.review_id,
                rv.vote_type,
                rv.voted_at,
                r.media_name,
                r.user_name as review_author,
                r.rating
            FROM review_votes rv
            JOIN reviews r ON rv.review_id = r.id
            WHERE LOWER(rv.user_name) = LOWER(?)
            ORDER BY rv.voted_at DESC
        """
        params = [user_name]
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        cur.execute(query, params)
        votes = cur.fetchall()
        
        conn.close()
        
        return [
            {
                'review_id': row['review_id'],
                'vote_type': row['vote_type'],
                'voted_at': row['voted_at'],
                'media_name': row['media_name'],
                'review_author': row['review_author'],
                'review_rating': row['rating']
            }
            for row in votes
        ]
