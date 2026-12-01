# Hassan Hassoun
import tkinter as tk

from ui.register import RegisterScreen
from database import initialize_database
from patterns.mediator import UIMediator
from ui.login import LoginScreen
from ui.dashboard import DashboardScreen
from ui.recovery import RecoveryScreen
from ui.car_listings import CarListingsScreen
from ui.search import SearchScreen
from ui.watchlist import WatchlistScreen
from ui.bookings import BookingsScreen
from ui.messages import MessagesScreen
from ui.notifications import NotificationsScreen
from ui.history import HistoryScreen
from ui.reviews import ReviewsScreen

def main():

    initialize_database()

    #create main app
    root = tk.Tk()
    root.title("DriveShare")
    root.geometry("1100x700")
    root.minsize(900, 600)
    root.configure(bg="#f1f5f9")

    #create mediator and register screen
    mediator = UIMediator(root)

    mediator.register_screen("login", LoginScreen)
    mediator.register_screen("register", RegisterScreen)
    mediator.register_screen("dashboard", DashboardScreen)
    mediator.register_screen("recovery", RecoveryScreen)
    mediator.register_screen("car_listings", CarListingsScreen)
    mediator.register_screen("search", SearchScreen)
    mediator.register_screen("watchlist", WatchlistScreen)
    mediator.register_screen("bookings", BookingsScreen)
    mediator.register_screen("messages", MessagesScreen)
    mediator.register_screen("notifications", NotificationsScreen)
    mediator.register_screen("history", HistoryScreen)
    mediator.register_screen("reviews", ReviewsScreen)

    #login screen
    mediator.show_screen("login")

    root.mainloop()


if __name__ == "__main__":
    main()