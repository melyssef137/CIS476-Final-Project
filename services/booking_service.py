#Moe
from datetime import date
from database import get_connection
from patterns.singleton import SessionManager
from patterns.observer import get_watch_availability
from patterns.observer import notify_booking_change


class BookingService:

    #create new reservation for car

    def book_car(self, car_id, start_date, end_date):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)

            if end <= start:
                return False, "Invalid rental dates"

            if start < date.today():
                return False, "Cannot book past dates"

            start_date = start.isoformat()
            end_date = end.isoformat()

        except ValueError:
            return False, "Use YYYY-MM-DD for dates"

        conn = get_connection()

        try:
            #prevents two users from booking at same time

            conn.execute("BEGIN IMMEDIATE")

            car = conn.execute("""
                SELECT * FROM cars
                WHERE id = ? AND status = 'Active'
            """, (car_id,)).fetchone()

            if car is None:
                return False, "Car is not available"

            if car["owner_id"] == user["id"]:
                return False, "You cannot rent your own car"

            if start_date < car["available_from"]:
                return False, "Car is unavailable on these dates"

            if end_date > car["available_until"]:
                return False, "Car is unavailable on these dates"

            #check for overlapping reservations

            existing = conn.execute("""
                SELECT id FROM bookings
                WHERE car_id = ?
                AND status IN ('Pending', 'Confirmed')
                AND start_date < ?
                AND end_date > ?
            """, (car_id, end_date, start_date)).fetchone()

            if existing:
                return False, "Car is already booked for these dates"

            #calculate total price

            days = (end - start).days
            total_price = days * car["price_per_day"]

            conn.execute("""
                INSERT INTO bookings (
                    car_id, renter_id, start_date,
                    end_date, total_price
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                car_id,
                user["id"],
                start_date,
                end_date,
                total_price
            ))

            #notify owner about booking request

            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                car["owner_id"],
                f"New booking request for your {car['model']}."
            ))

            #notify renter about booking 

            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                user["id"],
                "Your booking request has been submitted"
            ))

            conn.commit()

            return True, "Booking request submitted"

        finally:
            conn.close()

    #get reservations made by current renter

    def get_my_bookings(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        bookings = conn.execute("""
            SELECT bookings.*, cars.make, cars.model,
                   cars.owner_id
            FROM bookings
            JOIN cars ON bookings.car_id = cars.id
            WHERE bookings.renter_id = ?
            ORDER BY bookings.id DESC
        """, (user["id"],)).fetchall()

        conn.close()

        return bookings

    #get booking requests for owners cars
    
    def get_owner_bookings(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        bookings = conn.execute("""
            SELECT bookings.*, cars.make, cars.model,
                   users.name AS renter_name
            FROM bookings
            JOIN cars ON bookings.car_id = cars.id
            JOIN users ON bookings.renter_id = users.id
            WHERE cars.owner_id = ?
            ORDER BY bookings.id DESC
        """, (user["id"],)).fetchall()

        conn.close()

        return bookings

    #allow owner to confirm or reject booking
    
    def update_booking_status(self, booking_id, status):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        if status not in ["Confirmed", "Rejected"]:
            return False, "Invalid booking status"

        conn = get_connection()

        try:
            conn.execute("BEGIN IMMEDIATE")

            booking = conn.execute("""
                SELECT bookings.*, cars.owner_id
                FROM bookings
                JOIN cars ON bookings.car_id = cars.id
                WHERE bookings.id = ?
                AND cars.owner_id = ?
            """, (booking_id, user["id"])).fetchone()

            if booking is None:
                return False, "Booking not found or access denied"

            if booking["status"] != "Pending":
                return False, "Booking has already been processed"
            #save availability before changing booking
            
            car = conn.execute("""
                SELECT * FROM cars WHERE id = ?
            """, (booking["car_id"],)).fetchone()

            availability = get_watch_availability(conn, car) 

            conn.execute("""
                UPDATE bookings
                SET status = ?
                WHERE id = ?
            """, (status, booking_id))

            #notify watchers if rental dates are available

            if status == "Rejected":
                notify_booking_change(
                    conn, car, availability
                )

            #notify renter about owners decision

            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                booking["renter_id"],
                f"Your booking #{booking_id} was {status.lower()}."
            ))

            conn.commit()

            return True, f"Booking {status.lower()} successfully"

        finally:
            conn.close()

    
    #get rental history for both owners and renters
    
    def get_rental_history(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        history = conn.execute("""
            SELECT bookings.*, cars.make, cars.model,
                   cars.owner_id,
                   owners.name AS owner_name,
                   renters.name AS renter_name
            FROM bookings
            JOIN cars ON bookings.car_id = cars.id
            JOIN users AS owners ON cars.owner_id = owners.id
            JOIN users AS renters ON bookings.renter_id = renters.id
            WHERE bookings.renter_id = ?
               OR cars.owner_id = ?
            ORDER BY bookings.id DESC
        """, (user["id"], user["id"])).fetchall()

        conn.close()

        return history

    #allow owner to mark finished rental as complete

    def complete_booking(self, booking_id):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        conn = get_connection()

        try:
            conn.execute("BEGIN IMMEDIATE")

            booking = conn.execute("""
                SELECT bookings.*, cars.owner_id
                FROM bookings
                JOIN cars ON bookings.car_id = cars.id
                WHERE bookings.id = ?
                AND cars.owner_id = ?
            """, (booking_id, user["id"])).fetchone()

            if booking is None:
                return False, "Booking not found or access denied"

            if booking["status"] != "Confirmed":
                return False, "Booking must be confirmed"

            if booking["payment_status"] != "Paid":
                return False, "Booking must be paid first"

            if date.today() < date.fromisoformat(booking["end_date"]):
                return False, "The rental period has not ended"

            conn.execute("""
                UPDATE bookings
                SET status = 'Completed'
                WHERE id = ?
            """, (booking_id,))

            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (
                booking["renter_id"],
                "Your rental is complete. You can now leave a review"
            ))

            conn.commit()

            return True, "Rental completed successfully"

        finally:
            conn.close()