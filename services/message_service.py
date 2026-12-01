# Hassan Hassoun
from database import get_connection
from patterns.singleton import SessionManager


class MessageService:

    # send a message from the logged-in user to another user.
    def send_message(self, receiver_email, message):
        user = SessionManager().get_user()

        if user is None:
            return False, "Please log in first."

        if not message.strip():
            return False, "Message cannot be empty."

        conn = get_connection()

        try:
            receiver = conn.execute("""
                SELECT id FROM users WHERE email = ?
            """, (receiver_email.strip().lower(),)).fetchone()

            if receiver is None:
                return False, "User not found."

            if receiver["id"] == user["id"]:
                return False, "You cannot message yourself."

          
            conn.execute("""
                INSERT INTO messages (
                    sender_id, receiver_id, message
                )
                VALUES (?, ?, ?)
            """, (
                user["id"],
                receiver["id"],
                message.strip()
            ))

            # notify the receiver about the new message
            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                receiver["id"],
                f"New message from {user['name']}."
            ))

            conn.commit()

            return True, "Message sent successfully!"

        finally:
            conn.close()

    # retrieve messages received by the current user.
    def get_inbox(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        messages = conn.execute("""
            SELECT messages.*, users.name AS sender_name,
                   users.email AS sender_email
            FROM messages
            JOIN users ON messages.sender_id = users.id
            WHERE messages.receiver_id = ?
            ORDER BY messages.id DESC
        """, (user["id"],)).fetchall()

        conn.close()

        return messages

    # retrieve messages sent by the current user.
    def get_sent_messages(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        messages = conn.execute("""
            SELECT messages.*, users.name AS receiver_name,
                   users.email AS receiver_email
            FROM messages
            JOIN users ON messages.receiver_id = users.id
            WHERE messages.sender_id = ?
            ORDER BY messages.id DESC
        """, (user["id"],)).fetchall()

        conn.close()

        return messages

    # marks a specific message as read for the current user.
    def mark_as_read(self, message_id):
        user = SessionManager().get_user()

        if user is None:
            return False

        conn = get_connection()

        cursor = conn.execute("""
            UPDATE messages
            SET is_read = 1
            WHERE id = ? AND receiver_id = ?
        """, (message_id, user["id"]))

        updated = cursor.rowcount

        conn.commit()
        conn.close()

        return updated > 0