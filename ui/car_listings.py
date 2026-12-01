#Moe
import tkinter as tk
from tkinter import ttk, messagebox

from patterns.builder import CarBuilder
from patterns.singleton import SessionManager
from services.car_service import CarService


class CarListingsScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.car_service = CarService()
        self.user = SessionManager().get_user()
        self.selected_car = None

        self.create_widgets()
        self.load_cars()

    #create car management 
    
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="My Car Listings",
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

        #form for adding and updating vehicles
        
        form = tk.Frame(body, bg="white", padx=15, pady=15)
        form.pack(side="left", fill="y", padx=(0, 15))

        tk.Label(
            form,
            text="Vehicle Information",
            font=("Arial", 16, "bold"),
            bg="white"
        ).grid(row=0, column=0, columnspan=2, pady=10)

        fields = [
            "Make",
            "Model",
            "Year",
            "Mileage",
            "Pickup Location",
            "Daily Price",
            "Available From",
            "Available Until",
            "Description"
        ]

        self.entries = {}

        for i, field in enumerate(fields):

            tk.Label(
                form, text=field, bg="white"
            ).grid(
                row=i + 1, column=0,
                sticky="w", pady=5
            )

            entry = tk.Entry(form, width=24)

            entry.grid(
                row=i + 1, column=1,
                padx=8, pady=5, ipady=3
            )

            self.entries[field] = entry

        tk.Label(
            form,
            text="Transmission",
            bg="white"
        ).grid(row=10, column=0, sticky="w", pady=5)

        self.transmission = ttk.Combobox(
            form,
            values=["Automatic", "Manual"],
            state="readonly",
            width=21
        )

        self.transmission.current(0)
        self.transmission.grid(row=10, column=1, pady=5)

        tk.Label(
            form,
            text="Date format: YYYY-MM-DD",
            bg="white",
            fg="#64748b"
        ).grid(row=11, column=0, columnspan=2, pady=5)

        #buttons for managing car listings
        
        buttons = [
            ("Add Car", self.add_car, "#2563eb"),
            ("Update Price and Dates", self.update_car, "#15803d"),
            ("Deactivate Car", self.deactivate_car, "#dc2626"),
            ("Clear Form", self.clear_form, "#64748b")
        ]

        for i, (text, command, color) in enumerate(buttons):

            tk.Button(
                form,
                text=text,
                command=command,
                bg=color,
                fg="white",
                cursor="hand2"
            ).grid(
                row=12 + i,
                column=0,
                columnspan=2,
                sticky="ew",
                pady=3,
                ipady=3
            )

        #table showing owners vehicles
        
        table_frame = tk.Frame(body, bg="white")
        table_frame.pack(side="right", fill="both", expand=True)

        tk.Label(
            table_frame,
            text="Your Vehicles",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=15)

        columns = ("id", "car", "year", "price", "status")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = [
            ("id", "ID", 40),
            ("car", "Vehicle", 150),
            ("year", "Year", 60),
            ("price", "Price/Day", 90),
            ("status", "Status", 80)
        ]

        for column, heading, width in headings:
            self.table.heading(column, text=heading)
            self.table.column(column, width=width, anchor="center")

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_car
        )

        tk.Label(
            table_frame,
            text="Select a vehicle to update its price or availability.",
            bg="white",
            fg="#64748b",
            wraplength=350
        ).pack(pady=10)

    #read daily price in dollars

    def get_price(self):

        price = int(self.entries["Daily Price"].get().strip())

        if price <= 0:
            raise ValueError("Enter a valid positive price.")

        return price

    #get owners cars and display them in table
    
    def load_cars(self):

        for item in self.table.get_children():
            self.table.delete(item)

        cars = self.car_service.get_my_cars()

        for car in cars:

            name = car["make"] + " " + car["model"]
            price = car["price_per_day"]

            self.table.insert(
                "",
                "end",
                values=(
                    car["id"],
                    name,
                    car["year"],
                    f"${price:.2f}",
                    car["status"]
                )
            )

    #build new car listing using builder pattern
    
    def add_car(self):

        try:
            car = (
                CarBuilder()
                .set_owner(self.user["id"])
                .set_details(
                    self.entries["Make"].get().strip(),
                    self.entries["Model"].get().strip(),
                    int(self.entries["Year"].get()),
                    int(self.entries["Mileage"].get())
                )
                .set_location(
                    self.entries["Pickup Location"].get().strip()
                )
                .set_price(self.get_price())
                .set_availability(
                    self.entries["Available From"].get().strip(),
                    self.entries["Available Until"].get().strip()
                )
                .set_description(
                    self.entries["Description"].get().strip()
                )
                .set_transmission(self.transmission.get())
                .build()
            )

        except ValueError:
            messagebox.showerror(
                "Car Listing",
                "Enter a valid year, mileage, and daily price"
            )
            return

        success, message = self.car_service.add_car(car)

        if success:
            messagebox.showinfo("Car Listing", message)
            self.clear_form()
            self.load_cars()
        else:
            messagebox.showerror("Car Listing", message)

    #display selected vehicle's information
    
    def select_car(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(selected[0], "values")

        self.selected_car = int(values[0])

        car = self.car_service.get_car(self.selected_car)

        if car is None:
            return

        details = {
            "Make": car["make"],
            "Model": car["model"],
            "Year": car["year"],
            "Mileage": car["mileage"],
            "Pickup Location": car["location"],
            "Daily Price": str(car["price_per_day"]),
            "Available From": car["available_from"],
            "Available Until": car["available_until"],
            "Description": car["description"] or ""
        }

        for field, value in details.items():

            self.entries[field].delete(0, tk.END)
            self.entries[field].insert(0, str(value))

        self.transmission.set(car["transmission"] or "Automatic")

    #update selected car's price and availability
    
    def update_car(self):

        if self.selected_car is None:
            messagebox.showwarning(
                "Car Listing", "Please select a car first."
            )
            return

        try:
            price = self.get_price()

        except ValueError:
            messagebox.showerror(
                "Car Listing", "Enter a valid daily price."
            )
            return

        start = self.entries["Available From"].get().strip()
        end = self.entries["Available Until"].get().strip()

        success, message = self.car_service.update_car(
            self.selected_car, price, start, end
        )

        if success:
            messagebox.showinfo("Car Listing", message)
            self.clear_form()
            self.load_cars()
        else:
            messagebox.showerror("Car Listing", message)

    #remove vehicle from active rental listings
    
    def deactivate_car(self):

        if self.selected_car is None:
            messagebox.showwarning(
                "Car Listing", "Please select a car first"
            )
            return

        confirm = messagebox.askyesno(
            "Deactivate Car",
            "Are you sure you want to deactivate this car?"
        )

        if not confirm:
            return

        success, message = self.car_service.deactivate_car(
            self.selected_car
        )

        if success:
            messagebox.showinfo("Car Listing", message)
            self.clear_form()
            self.load_cars()
        else:
            messagebox.showerror("Car Listing", message)

    #clear form and selected vehicle
    
    def clear_form(self):

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.transmission.current(0)
        self.selected_car = None

        for item in self.table.selection():
            self.table.selection_remove(item)