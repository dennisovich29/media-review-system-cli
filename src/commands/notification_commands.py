"""
CLI commands for user notifications.
Implements Observer Pattern demonstration.
"""

from services.notification_service import NotificationService


def register_notification_commands(*_a, **_kw):
    pass


def handle_notification(args, notification_service: NotificationService):
    """Legacy command: show reviews for a media item."""
    media_name = args.notification
    try:
        # Get all reviews for the media (old behavior)
        conn = notification_service._get_connection() if hasattr(notification_service, '_get_connection') else None
        if conn:
            rows = conn.execute(
                "SELECT user_name, rating, comment, created_at FROM reviews WHERE media_name = ? COLLATE NOCASE ORDER BY created_at DESC",
                (media_name,)
            ).fetchall()
            conn.close()
            
            if not rows:
                print(f"No reviews for '{media_name}'.")
                return
            
            print(f"Reviews for '{media_name}':\n")
            for r in rows:
                print(f"  [{r['created_at']}]  {r['user_name']} rated {r['rating']}/5 — \"{r['comment']}\"")
        else:
            print(f"No notifications for '{media_name}'.")
    except Exception as e:
        print(f"✘ {e}")


def handle_notifications(args, services):
    """Show notifications for a user (Observer Pattern)."""
    user_name = args.user or args.notifications
    if not user_name:
        print("❌ Error: Must specify --user or --notifications <user>")
        return
    
    unread_only = getattr(args, 'unread', False)
    
    notif_service = services.get("notification_service")
    if not notif_service:
        notif_service = NotificationService()
    
    try:
        notifications = notif_service.get_user_notifications(user_name, unread_only)
        
        if not notifications:
            status = "unread" if unread_only else ""
            print(f"No {status} notifications for {user_name}".strip())
            return
        
        print(f"\n{'='*80}")
        print(f"Notifications for {user_name} {'(unread only)' if unread_only else ''}")
        print(f"{'='*80}")
        
        for notif in notifications:
            status = "📬" if not notif["is_read"] else "✅"
            print(f"\n{status} [{notif['id']}] {notif['message']}")
            print(f"   Media: {notif['media_name']}")
            print(f"   Time: {notif['created_at']}")
        
        print(f"\n{'='*80}")
        print(f"Total: {len(notifications)} notification(s)")
        
    except ValueError as e:
        print(f"❌ Error: {e}")


def handle_mark_read(args, services):
    """Mark notification(s) as read."""
    user_name = args.user or args.mark_read
    if not user_name:
        print("❌ Error: Must specify --user or --mark-read <user>")
        return
    
    notif_id = getattr(args, 'notification_id', None)
    
    notif_service = services.get("notification_service")
    if not notif_service:
        notif_service = NotificationService()
    
    try:
        count = notif_service.mark_as_read(user_name, notif_id)
        
        if notif_id:
            print(f"✔ Marked notification {notif_id} as read")
        else:
            print(f"✔ Marked {count} notification(s) as read for {user_name}")
    
    except ValueError as e:
        print(f"❌ Error: {e}")
