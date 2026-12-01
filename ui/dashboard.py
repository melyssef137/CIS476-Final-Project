# Hassan Hassoun
import tkinter as tk

from patterns.singleton import SessionManager
from patterns.proxy import PaymentProxy
from services.auth_service import AuthService
from services.notification_service import NotificationService


class DashboardScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.auth = AuthService()
        self.payment = PaymentProxy()
        self.notifications = NotificationService()
        self.user = SessionManager().get_user()

        self.create_widgets()

    # dashboard menu
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b", height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="DriveShare",
            font=("Arial", 24, "bold"),
            bg="#1e293b",
            fg="white"
        ).pack(side="left", padx=25, pady=18)

        tk.Button(
            header,
            text="Logout",
            command=self.logout,
            bg="#dc2626",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side="right", padx=25)

        body = tk.Frame(self, bg="#f1f5f9")
        body.pack(fill="both", expand=True, padx=30, pady=25)

        # users name and welcome message
        tk.Label(
            body,
            text=f"Welcome, {self.user['name']}!",
            font=("Arial", 24, "bold"),
            bg="#f1f5f9",
            fg="#1e293b"
        ).pack(anchor="w")

        tk.Label(
            body,
            text="Manage your rentals and explore available cars.",
            font=("Arial", 12),
            bg="#f1f5f9",
            fg="#64748b"
        ).pack(anchor="w", pady=(5, 20))

        # account information 
        info = tk.Frame(body, bg="white")
        info.pack(fill="x", pady=(0, 20))

        balance = self.payment.get_balance()
        unread = self.notifications.get_unread_count()

        tk.Label(
            info,
            text=f"Account Balance: ${balance:,.2f}",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#15803d"
        ).pack(side="left", padx=20, pady=20)

        tk.Label(
            info,
            text=f"Unread Notifications: {unread}",
            font=("Arial", 12),
            bg="white",
            fg="#2563eb"
        ).pack(side="right", padx=20)

        menu = tk.Frame(body, bg="#f1f5f9")
        menu.pack(fill="both", expand=True)

        
        features = [
            ("Search Cars", "Find available rental cars", "search"),
            ("My Car Listings", "Add and manage your cars", "car_listings"),
            ("My Bookings", "Manage reservations and payments", "bookings"),
            ("Watchlist", "Track prices and availability", "watchlist"),
            ("Messages", "Contact owners and renters", "messages"),
            ("Notifications", "View your latest updates", "notifications"),
            ("Rental History", "View previous reservations", "history"),
            ("Reviews", "View and submit ratings", "reviews")
        ]

        for i, feature in enumerate(features):

            title, description, screen = feature

            card = tk.Frame(
                menu,
                bg="white",
                padx=15,
                pady=12
            )

            card.grid(
                row=i // 3,
                column=i % 3,
                padx=8,
                pady=8,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 14, "bold"),
                bg="white",
                fg="#1e293b"
            ).pack(pady=(0, 5))

            tk.Label(
                card,
                text=description,
                font=("Arial", 10),
                bg="white",
                fg="#64748b"
            ).pack()

            tk.Button(
                card,
                text="Open",
                command=lambda name=screen:
                    self.mediator.notify(name),
                bg="#2563eb",
                fg="white",
                width=18,
                cursor="hand2"
            ).pack(pady=(10, 0))

        for column in range(3):
            menu.columnconfigure(column, weight=1)

    
    def logout(self):
        self.auth.logout()
        self.mediator.notify("logout")