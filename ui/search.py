#Moe
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from services.car_service import CarService
from services.booking_service import BookingService


class SearchScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.car_service = CarService()
        self.booking_service = BookingService()

        self.selected_car = None
        self.search_dates = None

        self.create_widgets()

    #create search

    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Search Cars",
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
        body.pack(fill="both", expand=True, padx=25, pady=20)

        #search filters

        filters = tk.Frame(body, bg="white", padx=15, pady=15)
        filters.pack(fill="x")

        fields = [
            "Pickup Location",
            "Start Date",
            "End Date",
            "Max Price"
        ]

        self.entries = {}

        for i, field in enumerate(fields):

            tk.Label(
                filters,
                text=field,
                bg="white"
            ).grid(row=0, column=i, padx=8, sticky="w")

            entry = tk.Entry(filters, width=20)

            entry.grid(
                row=1, column=i,
                padx=8, pady=8, ipady=4
            )

            self.entries[field] = entry

        tk.Button(
            filters,
            text="Search",
            command=self.search_cars,
            bg="#2563eb",
            fg="white",
            width=12,
            cursor="hand2"
        ).grid(row=1, column=4, padx=10, ipady=3)

        tk.Label(
            filters,
            text="Date format: YYYY-MM-DD | Max price - optional",
            bg="white",
            fg="#64748b"
        ).grid(row=2, column=0, columnspan=5, sticky="w")

        #table for available vehicles

        results = tk.Frame(body, bg="white")
        results.pack(fill="both", expand=True, pady=15)

        tk.Label(
            results,
            text="Available Vehicles",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=12)

        columns = (
            "id", "vehicle", "year", "mileage",
            "location", "price", "transmission"
        )

        self.table = ttk.Treeview(
            results,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=8
        )

        headings = [
            ("id", "ID", 40),
            ("vehicle", "Vehicle", 160),
            ("year", "Year", 60),
            ("mileage", "Mileage", 90),
            ("location", "Location", 140),
            ("price", "Price/Day", 100),
            ("transmission", "Transmission", 110)
        ]

        for column, heading, width in headings:

            self.table.heading(column, text=heading)

            self.table.column(
                column, width=width, anchor="center"
            )

        self.table.pack(
            fill="both", expand=True, padx=15, pady=5
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_car
        )

        self.result_label = tk.Label(
            results,
            text="Enter your preferences to find a car.",
            bg="white",
            fg="#64748b"
        )
        self.result_label.pack(pady=8)

        #display selected car details and cost

        details = tk.Frame(body, bg="white", padx=15, pady=12)
        details.pack(fill="x")

        self.car_label = tk.Label(
            details,
            text="No vehicle selected",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1e293b"
        )
        self.car_label.pack(anchor="w")

        self.description_label = tk.Label(
            details,
            text="",
            bg="white",
            fg="#64748b",
            wraplength=850
        )
        self.description_label.pack(anchor="w", pady=4)

        self.total_label = tk.Label(
            details,
            text="Total Rental Cost: $0.00",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#15803d"
        )
        self.total_label.pack(anchor="w", pady=5)

        tk.Button(
            details,
            text="Request Booking",
            command=self.book_car,
            bg="#2563eb",
            fg="white",
            width=20,
            cursor="hand2"
        ).pack(anchor="e", ipady=4)

    #confirm filters and find available cars

    def search_cars(self):

        location = self.entries["Pickup Location"].get().strip()
        start = self.entries["Start Date"].get().strip()
        end = self.entries["End Date"].get().strip()
        price = self.entries["Max Price"].get().strip()

        self.selected_car = None
        self.search_dates = None

        for item in self.table.get_children():
            self.table.delete(item)

        self.car_label.config(text="No vehicle selected")
        self.description_label.config(text="")
        self.total_label.config(text="Total Rental Cost: $0.00")
        self.result_label.config(text="Enter valid search preferences")

        try:
            start_date = date.fromisoformat(start)
            end_date = date.fromisoformat(end)

            if start_date < date.today():
                raise ValueError("Start date cannot be in the past")

            if end_date <= start_date:
                raise ValueError("End date must be after start date")

        except ValueError:
            messagebox.showerror(
                "Search",
                "Enter valid rental dates using YYYY-MM-DD"
            )
            return

        max_price = None

        if price:
            try:
                max_price = int(price)

                if max_price <= 0:
                    raise ValueError()

            except ValueError:
                messagebox.showerror(
                    "Search", "Enter a valid maximum price"
                )
                return

        self.search_dates = (
            start_date.isoformat(),
            end_date.isoformat()
        )

        cars = self.car_service.search_cars(
            location,
            self.search_dates[0],
            self.search_dates[1],
            max_price
        )

        for car in cars:

            self.table.insert(
                "",
                "end",
                values=(
                    car["id"],
                    car["make"] + " " + car["model"],
                    car["year"],
                    car["mileage"],
                    car["location"],
                    f'${car["price_per_day"]:.2f}',
                    car["transmission"]
                )
            )

        self.result_label.config(
            text=f"{len(cars)} available vehicle(s) found."
        )

    #display selected car and cost

    def select_car(self, event):

        selected = self.table.selection()

        if not selected or self.search_dates is None:
            return

        values = self.table.item(selected[0], "values")
        car_id = int(values[0])

        car = self.car_service.get_car(car_id)

        if car is None:
            self.selected_car = None
            return

        self.selected_car = car_id

        start = date.fromisoformat(self.search_dates[0])
        end = date.fromisoformat(self.search_dates[1])

        days = (end - start).days
        total = days * car["price_per_day"]

        self.car_label.config(
            text=f'{car["year"]} {car["make"]} {car["model"]}'
        )

        self.description_label.config(
            text=car["description"] or "No description provided"
        )

        self.total_label.config(
            text=f"Total Rental Cost: ${total:.2f} ({days} days)"
        )

    #submit booking request
    
    def book_car(self):

        if self.selected_car is None or self.search_dates is None:
            messagebox.showwarning(
                "Booking", "Please select a vehicle first"
            )
            return

        start, end = self.search_dates

        confirm = messagebox.askyesno(
            "Confirm Booking",
            f"Request this vehicle from {start} to {end}?"
        )

        if not confirm:
            return

        success, message = self.booking_service.book_car(
            self.selected_car, start, end
        )

        if success:
            messagebox.showinfo("Booking", message)
            self.search_cars()

        else:
            messagebox.showerror("Booking", message)
