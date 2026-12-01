#Moe
from datetime import date
from database import get_connection
from patterns.singleton import SessionManager
from patterns.observer import notify_watchers


class CarService:

    #check car info and save to database

    def add_car(self, car):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        if car.owner_id != user["id"]:
            return False, "Invalid car owner"

        if not car.make.strip() or not car.model.strip():
            return False, "Enter the car make and model"

        if not car.location.strip():
            return False, "Enter a pickup location"

        if car.year < 1900 or car.year > date.today().year + 1:
            return False, "Invalid car year"

        if car.mileage < 0:
            return False, "Mileage can't be negative"

        if car.price_per_day <= 0:
            return False, "Price must be greater than zero"

        try:
            start = date.fromisoformat(car.available_from)
            end = date.fromisoformat(car.available_until)

            if end <= start:
                return False, "Invalid availability dates"

        except ValueError:
            return False, "Use YYYY-MM-DD for dates"

        conn = get_connection()

        try:
            conn.execute("""
                INSERT INTO cars (
                    owner_id, make, model, year, mileage,
                    location, price_per_day, available_from,
                    available_until, description, transmission,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                car.owner_id,
                car.make,
                car.model,
                car.year,
                car.mileage,
                car.location,
                car.price_per_day,
                car.available_from,
                car.available_until,
                car.description,
                car.transmission,
                car.status
            ))

            conn.commit()

            return True, "Car listed successfully"

        finally:
            conn.close()

    #get all active car listings

    def get_all_cars(self):
        conn = get_connection()

        cars = conn.execute("""
            SELECT * FROM cars
            WHERE status = 'Active'
        """).fetchall()

        conn.close()

        return cars

    #get cars belonging to logged in owner

    def get_my_cars(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        cars = conn.execute("""
            SELECT * FROM cars
            WHERE owner_id = ?
        """, (user["id"],)).fetchall()

        conn.close()

        return cars

    #get one car using its ID

    def get_car(self, car_id):
        conn = get_connection()

        car = conn.execute("""
            SELECT * FROM cars WHERE id = ?
        """, (car_id,)).fetchone()

        conn.close()

        return car

        #allow owners to update car's price and availability

    def update_car(self, car_id, price, start_date, end_date):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        if price <= 0:
            return False, "Price must be greater than zero"

        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)

            if end <= start:
                return False, "Invalid availability dates"

        except ValueError:
            return False, "Use YYYY-MM-DD for dates"

        conn = get_connection()

        try:
            conn.execute("BEGIN IMMEDIATE")

            car = conn.execute("""
                SELECT * FROM cars
                WHERE id = ? AND owner_id = ?
            """, (car_id, user["id"])).fetchone()

            if car is None:
                return False, "Car not found or access denied"

            #don't change availability outside bookings

            booking = conn.execute("""
                SELECT id FROM bookings
                WHERE car_id = ?
                AND status IN ('Pending', 'Confirmed')
                AND (start_date < ? OR end_date > ?)
            """, (car_id, start_date, end_date)).fetchone()

            if booking:
                return False, "Dates conflict with previous bookings"

            conn.execute("""
                UPDATE cars
                SET price_per_day = ?,
                    available_from = ?,
                    available_until = ?
                WHERE id = ?
            """, (price, start_date, end_date, car_id))

                        #get updated car info

            updated_car = conn.execute("""
                SELECT * FROM cars WHERE id = ?
            """, (car_id,)).fetchone()

            #notify renters watching car

            notify_watchers(conn, car, updated_car)

            conn.commit()

            return True, "Car updated successfully"

        finally:
            conn.close()

    #remove car from active listings

    def deactivate_car(self, car_id):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        conn = get_connection()

        try:
            cursor = conn.execute("""
                UPDATE cars
                SET status = 'Inactive'
                WHERE id = ? AND owner_id = ?
            """, (car_id, user["id"]))

            if cursor.rowcount == 0:
                return False, "Car not found or access denied"

            conn.commit()

            return True, "Car listing deactivated"

        finally:
            conn.close()

    #check if car is available for selected dates

    def is_available(self, car_id, start_date, end_date):
        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)

            if end <= start:
                return False

        except ValueError:
            return False

        conn = get_connection()

        try:
            car = conn.execute("""
                SELECT * FROM cars
                WHERE id = ? AND status = 'Active'
            """, (car_id,)).fetchone()

            if car is None:
                return False

            if start_date < car["available_from"]:
                return False

            if end_date > car["available_until"]:
                return False

            #check for overlapping reservations

            booking = conn.execute("""
                SELECT id FROM bookings
                WHERE car_id = ?
                AND status IN ('Pending', 'Confirmed')
                AND start_date < ?
                AND end_date > ?
            """, (car_id, end_date, start_date)).fetchone()

            return booking is None

        finally:
            conn.close()

    #search for cars using renter's filters

    def search_cars(self, location, start_date, end_date,
                    max_price=None):

        cars = self.get_all_cars()
        results = []

        user = SessionManager().get_user()

        for car in cars:

            #renters cannot rent their own cars
            
            if user and car["owner_id"] == user["id"]:
                continue

            if location.lower() not in car["location"].lower():
                continue

            if max_price is not None:
                if car["price_per_day"] > max_price:
                    continue

            if self.is_available(
                car["id"], start_date, end_date
            ):
                results.append(car)

        return results