#Moe
from datetime import date
from database import get_connection
from patterns.singleton import SessionManager


class WatchlistService:

    #add car to watchlist

    def watch_car(self, car_id, target_price,
                  start_date, end_date):

        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        if target_price is not None and target_price <= 0:
            return False, "Invalid price"

        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)

            if end <= start:
                return False, "Invalid rental date"

            start_date = start.isoformat()
            end_date = end.isoformat()

        except ValueError:
            return False, "Use YYYY-MM-DD for dates"

        conn = get_connection()

        try:
            car = conn.execute("""
                SELECT * FROM cars WHERE id = ?
            """, (car_id,)).fetchone()

            if car is None:
                return False, "Car not found"

            if car["owner_id"] == user["id"]:
                return False, "You cannot watch own car"

           
            conn.execute("""
                INSERT INTO watchlist (
                    user_id, car_id, target_price,
                    desired_start_date, desired_end_date
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id, car_id)
                DO UPDATE SET
                    target_price = excluded.target_price,
                    desired_start_date = excluded.desired_start_date,
                    desired_end_date = excluded.desired_end_date
            """, (
                user["id"], car_id, target_price,
                start_date, end_date
            ))

            conn.commit()

            return True, "Car added to watchlist"

        finally:
            conn.close()

    #display all cars watched by user

    def get_watchlist(self):
        user = SessionManager().get_user()

        if user is None:
            return []

        conn = get_connection()

        watches = conn.execute("""
            SELECT watchlist.*, cars.make, cars.model,
                   cars.price_per_day, cars.location
            FROM watchlist
            JOIN cars ON watchlist.car_id = cars.id
            WHERE watchlist.user_id = ?
        """, (user["id"],)).fetchall()

        conn.close()

        return watches

    #remove car from watchlist
    
    def remove_watch(self, car_id):
        user = SessionManager().get_user()

        if user is None:
            return False, "Login First"

        conn = get_connection()

        cursor = conn.execute("""
            DELETE FROM watchlist
            WHERE user_id = ? AND car_id = ?
        """, (user["id"], car_id))

        removed = cursor.rowcount

        conn.commit()
        conn.close()

        if removed == 0:
            return False, "Car is not in your watchlist"

        return True, "Car removed from watchlist"