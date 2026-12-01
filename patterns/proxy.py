# Hassan Hassoun
from database import get_connection
from patterns.singleton import SessionManager
from services.payment_service import PaymentService


class PaymentProxy:

    def __init__(self):
        self.payment_service = PaymentService()

    # check payment conditions and forward the request to the real service if valid.
    def pay(self, booking_id):
        user = SessionManager().get_user()

        if user is None:
            return False, "Please log in first."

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

            if booking["renter_id"] != user["id"]:
                return False, "Access denied."

            if booking["status"] != "Confirmed":
                return False, "Booking must be confirmed first."

            if booking["payment_status"] == "Paid":
                return False, "Booking has already been paid."

            # renters current balance check logic
            renter = conn.execute("""
                SELECT balance FROM users WHERE id = ?
            """, (user["id"],)).fetchone()

            if renter["balance"] < booking["total_price"]:
                return False, "Insufficient balance."

            # Forward the payment to the real service.
            success, message = (
                self.payment_service.process_payment(
                    conn, booking
                )
            )

            conn.commit()

            return success, message

        finally:
            conn.close()

    # returns the current balance of the logged-in user.
    def get_balance(self):
        user = SessionManager().get_user()

        if user is None:
            return 0

        conn = get_connection()

        result = conn.execute("""
            SELECT balance FROM users WHERE id = ?
        """, (user["id"],)).fetchone()

        conn.close()

        return result["balance"]