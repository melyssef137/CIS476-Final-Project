# Hassan Hassoun
class PaymentService:

    # money transfer between renter and owner
    def process_payment(self, conn, booking):
        amount = booking["total_price"]
        renter_id = booking["renter_id"]
        owner_id = booking["owner_id"]

        # payment processing logic
        conn.execute("""
            UPDATE users
            SET balance = balance - ?
            WHERE id = ?
        """, (amount, renter_id))

        # payment processing logic
        conn.execute("""
            UPDATE users
            SET balance = balance + ?
            WHERE id = ?
        """, (amount, owner_id))

        # payment saving logic
        conn.execute("""
            INSERT INTO payments (
                booking_id, renter_id, owner_id, amount
            )
            VALUES (?, ?, ?, ?)
        """, (
            booking["id"],
            renter_id,
            owner_id,
            amount
        ))

        # booking status update logic
        conn.execute("""
            UPDATE bookings
            SET payment_status = 'Paid'
            WHERE id = ?
        """, (booking["id"],))

        # renter notification logic
        conn.execute("""
            INSERT INTO notifications (user_id, message)
            VALUES (?, ?)
        """, (
            renter_id,
            f"Payment of ${amount:.2f} was successful."
        ))

        # notification logic for the owner
        conn.execute("""
            INSERT INTO notifications (user_id, message)
            VALUES (?, ?)
        """, (
            owner_id,
            f"You received a payment of ${amount:.2f}."
        ))

        return True, "Payment successful!"