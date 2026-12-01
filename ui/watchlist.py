#Moe
import tkinter as tk
from tkinter import ttk, messagebox
from services.car_service import CarService
from services.watchlist_service import WatchlistService
from patterns.singleton import SessionManager


class WatchlistScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.car_service = CarService()
        self.watchlist_service = WatchlistService()
        self.user = SessionManager().get_user()

        self.create_widgets()
        self.load_cars()
        self.load_watchlist()

    #create watchlist interface

    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="My Watchlist",
            font=("Arial", 22, "bold"),
            bg="#1e293b",
            fg="white"
        ).pack(side="left", padx=25, pady=18)

        tk.Button(
            header,
            text="Back to Dashboard",
            command=lambda: self.mediator.notify(
                "back_to_dashboard"
            ),
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(side="right", padx=25)

        body = tk.Frame(self, bg="#f1f5f9")
        body.pack(fill="both", expand=True, padx=20, pady=15)

        #display cars that can be watched

        top = tk.Frame(body, bg="white", padx=15, pady=10)
        top.pack(fill="both", expand=True)

        tk.Label(
            top,
            text="Browse Vehicles",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=5)

        columns = ("id", "car", "location", "price")

        self.car_table = ttk.Treeview(
            top,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=5
        )

        headings = [
            ("id", "ID", 50),
            ("car", "Vehicle", 200),
            ("location", "Location", 150),
            ("price", "Daily Price", 100)
        ]

        for column, heading, width in headings:
            self.car_table.heading(column, text=heading)
            self.car_table.column(
                column, width=width, anchor="center"
            )

        self.car_table.pack(fill="both", expand=True, pady=5)

        #enter renter's preferences
        
        form = tk.Frame(top, bg="white")
        form.pack(fill="x", pady=8)

        fields = [
            "Target Price",
            "Desired Start Date",
            "Desired End Date"
        ]

        self.entries = {}

        for i, field in enumerate(fields):

            tk.Label(
                form, text=field, bg="white"
            ).grid(row=0, column=i, padx=10)

            entry = tk.Entry(form, width=22)
            entry.grid(row=1, column=i, padx=10, pady=5)

            self.entries[field] = entry

        tk.Button(
            form,
            text="Add to Watchlist",
            command=self.add_watch,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).grid(row=1, column=3, padx=10)

        tk.Label(
            top,
            text="Dates: YYYY-MM-DD | Target price - optional",
            bg="white",
            fg="#64748b"
        ).pack()

        #display saved vehicles
        
        bottom = tk.Frame(body, bg="white", padx=15, pady=10)
        bottom.pack(fill="both", expand=True, pady=(15, 0))

        tk.Label(
            bottom,
            text="Watched Vehicles",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=5)

        columns = (
            "id", "car", "price", "target", "start", "end"
        )

        self.watch_table = ttk.Treeview(
            bottom,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=5
        )

        headings = [
            ("id", "Car ID", 50),
            ("car", "Vehicle", 160),
            ("price", "Current Price", 110),
            ("target", "Target Price", 110),
            ("start", "Start Date", 110),
            ("end", "End Date", 110)
        ]

        for column, heading, width in headings:
            self.watch_table.heading(column, text=heading)
            self.watch_table.column(
                column, width=width, anchor="center"
            )

        self.watch_table.pack(fill="both", expand=True, pady=5)

        tk.Button(
            bottom,
            text="Remove Selected Vehicle",
            command=self.remove_watch,
            bg="#dc2626",
            fg="white",
            cursor="hand2"
        ).pack(pady=5)

    #load active cars belonging to other users
    
    def load_cars(self):

        for item in self.car_table.get_children():
            self.car_table.delete(item)

        for car in self.car_service.get_all_cars():

            if car["owner_id"] == self.user["id"]:
                continue

            self.car_table.insert(
                "",
                "end",
                values=(
                    car["id"],
                    car["make"] + " " + car["model"],
                    car["location"],
                    f'${car["price_per_day"]:.2f}'
                )
            )

    #display renter's saved watchlist
    
    def load_watchlist(self):

        for item in self.watch_table.get_children():
            self.watch_table.delete(item)

        watches = self.watchlist_service.get_watchlist()

        for watch in watches:

            target = watch["target_price"]

            if target is None:
                target = "Not set"
            else:
                target = f"${target:.2f}"

            self.watch_table.insert(
                "",
                "end",
                values=(
                    watch["car_id"],
                    watch["make"] + " " + watch["model"],
                    f'${watch["price_per_day"]:.2f}',
                    target,
                    watch["desired_start_date"],
                    watch["desired_end_date"]
                )
            )

    #save selected vehicle and preferences
    
    def add_watch(self):

        selected = self.car_table.selection()

        if not selected:
            messagebox.showwarning(
                "Watchlist", "Please select a vehicle"
            )
            return

        values = self.car_table.item(selected[0], "values")
        car_id = int(values[0])

        price = self.entries["Target Price"].get().strip()
        start = self.entries["Desired Start Date"].get().strip()
        end = self.entries["Desired End Date"].get().strip()

        target_price = None

        if price:
            try:
                target_price = int(price)

                if target_price <= 0:
                    raise ValueError()

            except ValueError:
                messagebox.showerror(
                    "Watchlist", "Enter a valid target price"
                )
                return

        success, message = self.watchlist_service.watch_car(
            car_id, target_price, start, end
        )

        if success:
            messagebox.showinfo("Watchlist", message)
            self.load_watchlist()

            for entry in self.entries.values():
                entry.delete(0, tk.END)

        else:
            messagebox.showerror("Watchlist", message)

    #remove selected vehicle from watchlist
    
    def remove_watch(self):

        selected = self.watch_table.selection()

        if not selected:
            messagebox.showwarning(
                "Watchlist", "Select a watched vehicle"
            )
            return

        values = self.watch_table.item(selected[0], "values")
        car_id = int(values[0])

        success, message = self.watchlist_service.remove_watch(
            car_id
        )

        if success:
            messagebox.showinfo("Watchlist", message)
            self.load_watchlist()

        else:
            messagebox.showerror("Watchlist", message)
