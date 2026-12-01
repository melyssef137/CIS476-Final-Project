# Hassan Hassoun
from database import get_connection
from patterns.singleton import SessionManager


class NotificationService:

    # notify the logged-in user about a specific event.
    def get_notifications(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        notifications = conn.execute("""
            SELECT * FROM notifications
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user["id"],)).fetchall()

        conn.close()

        return notifications

    # coutn unread notifications for the logged-in user.
    def get_unread_count(self):
        user = SessionManager().get_user()

        if user is None:
            return 0

        conn = get_connection()

        result = conn.execute("""
            SELECT COUNT(*) FROM notifications
            WHERE user_id = ? AND is_read = 0
        """, (user["id"],)).fetchone()

        conn.close()

        return result[0]

    # mark all the notifications as read for the logged-in user.
    def mark_all_as_read(self):
        user = SessionManager().get_user()

        if user is None:
            return False

        conn = get_connection()

        conn.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE user_id = ?
        """, (user["id"],))

        conn.commit()
        conn.close()

        return True