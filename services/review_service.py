# Hassan Hassoun
from database import get_connection
from patterns.singleton import SessionManager


class ReviewService:

    # allows owner or renter to submit a review
    def add_review(self, booking_id, rating, comment):
        user = SessionManager().get_user()

        if user is None:
            return False, "Please log in first."

        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return False, "Rating must be between 1 and 5."

        conn = get_connection()

        try:
            conn.execute("BEGIN IMMEDIATE")

            booking = conn.execute("""
                SELECT bookings.*, cars.owner_id
                FROM bookings
                JOIN cars ON bookings.car_id = cars.id
                WHERE bookings.id = ?
            """, (booking_id,)).fetchone()

            if booking is None:
                return False, "Booking not found."

            if booking["status"] != "Completed":
                return False, "Rental must be completed first."

            if booking["payment_status"] != "Paid":
                return False, "Rental must be paid first."

            # determine who is recieving the review
            if user["id"] == booking["renter_id"]:
                reviewed_user_id = booking["owner_id"]

            elif user["id"] == booking["owner_id"]:
                reviewed_user_id = booking["renter_id"]

            else:
                return False, "You cannot review this rental."

            # check if the user has already reviewed this booking
            existing = conn.execute("""
                SELECT id FROM reviews
                WHERE booking_id = ? AND reviewer_id = ?
            """, (booking_id, user["id"])).fetchone()

            if existing:
                return False, "You already reviewed this rental."

            conn.execute("""
                INSERT INTO reviews (
                    booking_id, reviewer_id,
                    reviewed_user_id, rating, comment
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                booking_id,
                user["id"],
                reviewed_user_id,
                rating,
                comment.strip()
            ))

            # notify the reviewed user about the new review
            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                reviewed_user_id,
                f"You received a {rating}-star review."
            ))

            conn.commit()

            return True, "Review submitted successfully!"

        finally:
            conn.close()

    # retrieve all reviews for a specific user.
    def get_reviews(self, user_id):
        conn = get_connection()

        reviews = conn.execute("""
            SELECT reviews.*, users.name AS reviewer_name
            FROM reviews
            JOIN users ON reviews.reviewer_id = users.id
            WHERE reviewed_user_id = ?
            ORDER BY reviews.id DESC
        """, (user_id,)).fetchall()

        conn.close()

        return reviews

    # see the average rating for a specific user.
    def get_average_rating(self, user_id):
        conn = get_connection()

        result = conn.execute("""
            SELECT AVG(rating) FROM reviews
            WHERE reviewed_user_id = ?
        """, (user_id,)).fetchone()

        conn.close()

        if result[0] is None:
            return 0

        return round(result[0], 1)