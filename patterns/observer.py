#Moe
from database import get_connection


class RenterObserver:

    def __init__(self, watch):
        self.watch = watch

    #check if watched car meets preferences

    def update(self, conn, old_car, new_car,
               was_available, is_available):

        reasons = []

        target_price = self.watch["target_price"]

        #check if price dropped to desired amount
        
        if target_price is not None:
            if (new_car["price_per_day"] < old_car["price_per_day"]
                    and new_car["price_per_day"] <= target_price):

                price = new_car["price_per_day"]

                reasons.append(
                    f"price dropped to ${price:.2f} per day"
                )

        #check if rental dates became available
        
        if self.watch["notify_availability"]:
            if not was_available and is_available:
                reasons.append("is now available for your dates")

        if reasons:
            car_name = new_car["make"] + " " + new_car["model"]

            message = car_name + ": " + ", ".join(reasons)

            conn.execute("""
                INSERT INTO notifications (user_id, message)
                VALUES (?, ?)
            """, (self.watch["user_id"], message))


class CarSubject:

    def __init__(self):
        self.observers = []

    #add renter to observer list

    def attach(self, observer):
        self.observers.append(observer)

    #remove renter from observer list
    
    def detach(self, observer):
        self.observers.remove(observer)

    #notify all renters watching car
    
    def notify(self, conn, old_car, new_car):
        for observer in self.observers:
            watch = observer.watch

            was_available = check_availability(
                conn, old_car, watch
            )

            is_available = check_availability(
                conn, new_car, watch
            )

            observer.update(
                conn, old_car, new_car,
                was_available, is_available
            )


#check availability for dates saved in watchlist

def check_availability(conn, car, watch):
    start = watch["desired_start_date"]
    end = watch["desired_end_date"]

    if not start or not end:
        return False

    if car["status"] != "Active":
        return False

    if start < car["available_from"]:
        return False

    if end > car["available_until"]:
        return False

    booking = conn.execute("""
        SELECT id FROM bookings
        WHERE car_id = ?
        AND status IN ('Pending', 'Confirmed')
        AND start_date < ?
        AND end_date > ?
    """, (car["id"], end, start)).fetchone()

    return booking is None


#load renters who are watching specific car

def notify_watchers(conn, old_car, new_car):
    watches = conn.execute("""
        SELECT * FROM watchlist WHERE car_id = ?
    """, (new_car["id"],)).fetchall()

    subject = CarSubject()

    for watch in watches:
        subject.attach(RenterObserver(watch))

    subject.notify(conn, old_car, new_car)

#save availability of watched cars before booking changes

def get_watch_availability(conn, car):
    watches = conn.execute("""
        SELECT * FROM watchlist WHERE car_id = ?
    """, (car["id"],)).fetchall()

    availability = []

    for watch in watches:
        observer = RenterObserver(watch)
        available = check_availability(conn, car, watch)

        availability.append((observer, available))

    return availability


#notify renters when rejected booking releases rental dates

def notify_booking_change(conn, car, availability):
    for observer, was_available in availability:

        is_available = check_availability(
            conn, car, observer.watch
        )

        observer.update(
            conn, car, car,
            was_available, is_available
        )