# Hassan Hassoun
import tkinter as tk
from tkinter import ttk, messagebox

from services.booking_service import BookingService
from patterns.proxy import PaymentProxy


class BookingsScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.booking_service = BookingService()
        self.payment_proxy = PaymentProxy()

        self.create_widgets()
        self.load_bookings()

    # booking and payment management UI.
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Bookings and Payments",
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

        # dislays the balance of the logged-in user.
        self.balance_label = tk.Label(
            body,
            font=("Arial", 16, "bold"),
            bg="#f1f5f9",
            fg="#15803d"
        )
        self.balance_label.pack(anchor="w", pady=(0, 10))

        # displayes the reservations made by the logged-in user.
        renter_frame = tk.Frame(
            body, bg="white", padx=15, pady=10
        )
        renter_frame.pack(fill="both", expand=True)

        tk.Label(
            renter_frame,
            text="My Reservations - Renter",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=5)

        self.renter_table = self.create_table(
            renter_frame, "Vehicle"
        )

        tk.Button(
            renter_frame,
            text="Pay for Selected Reservation",
            command=self.pay_booking,
            bg="#15803d",
            fg="white",
            cursor="hand2"
        ).pack(pady=8, ipady=3)

        # reservations made by the logged in user
        owner_frame = tk.Frame(
            body, bg="white", padx=15, pady=10
        )
        owner_frame.pack(
            fill="both", expand=True, pady=(15, 0)
        )

        tk.Label(
            owner_frame,
            text="Incoming Reservations - Owner",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=5)

        self.owner_table = self.create_table(
            owner_frame, "Vehicle / Renter"
        )

        buttons = tk.Frame(owner_frame, bg="white")
        buttons.pack(pady=8)

        tk.Button(
            buttons,
            text="Confirm Booking",
            command=lambda: self.update_status("Confirmed"),
            bg="#15803d",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=3)

        tk.Button(
            buttons,
            text="Reject Booking",
            command=lambda: self.update_status("Rejected"),
            bg="#dc2626",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=3)

        tk.Button(
            buttons,
            text="Complete Rental",
            command=self.complete_booking,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=3)

        tk.Button(
            buttons,
            text="Refresh",
            command=self.load_bookings,
            bg="#64748b",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=3)

    # reusable reservation table creation method.
    def create_table(self, parent, vehicle_heading):

        columns = (
            "id", "vehicle", "start", "end",
            "total", "status", "payment"
        )

        table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=5
        )

        headings = [
            ("id", "ID", 45),
            ("vehicle", vehicle_heading, 220),
            ("start", "Start Date", 100),
            ("end", "End Date", 100),
            ("total", "Total Cost", 100),
            ("status", "Status", 100),
            ("payment", "Payment", 100)
        ]

        for column, heading, width in headings:

            table.heading(column, text=heading)

            table.column(
                column,
                width=width,
                anchor="center"
            )

        table.pack(fill="both", expand=True, pady=5)

        return table

    # renter and owner bookings loading method.
    def load_bookings(self):

        balance = self.payment_proxy.get_balance()

        self.balance_label.config(
            text=f"Current Balance: ${balance:.2f}"
        )

        for item in self.renter_table.get_children():
            self.renter_table.delete(item)

        for item in self.owner_table.get_children():
            self.owner_table.delete(item)

        renter_bookings = self.booking_service.get_my_bookings()

        for booking in renter_bookings:

            vehicle = booking["make"] + " " + booking["model"]

            self.renter_table.insert(
                "",
                "end",
                values=(
                    booking["id"],
                    vehicle,
                    booking["start_date"],
                    booking["end_date"],
                    f'${booking["total_price"]:.2f}',
                    booking["status"],
                    booking["payment_status"]
                )
            )

        owner_bookings = self.booking_service.get_owner_bookings()

        for booking in owner_bookings:

            vehicle = (
                booking["make"] + " " +
                booking["model"] + " / " +
                booking["renter_name"]
            )

            self.owner_table.insert(
                "",
                "end",
                values=(
                    booking["id"],
                    vehicle,
                    booking["start_date"],
                    booking["end_date"],
                    f'${booking["total_price"]:.2f}',
                    booking["status"],
                    booking["payment_status"]
                )
            )

    # booking Id retrieval from the selected table row.
    def get_selected_booking(self, table):

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Bookings",
                "Please select a reservation first."
            )
            return None

        values = table.item(selected[0], "values")

        return int(values[0])

    # process payment using the proxy pattern 
    def pay_booking(self):

        booking_id = self.get_selected_booking(
            self.renter_table
        )

        if booking_id is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Payment",
            "Do you want to pay for this reservation?"
        )

        if not confirm:
            return

        success, message = self.payment_proxy.pay(
            booking_id
        )

        if success:
            messagebox.showinfo("Payment", message)
            self.load_bookings()

        else:
            messagebox.showerror("Payment", message)

    # allow the owner to update the status of booking
    def update_status(self, status):

        booking_id = self.get_selected_booking(
            self.owner_table
        )

        if booking_id is None:
            return

        confirm = messagebox.askyesno(
            "Update Booking",
            f"Change booking status to {status}?"
        )

        if not confirm:
            return

        success, message = (
            self.booking_service.update_booking_status(
                booking_id, status
            )
        )

        if success:
            messagebox.showinfo("Bookings", message)
            self.load_bookings()

        else:
            messagebox.showerror("Bookings", message)

    # mark a booked rental as complete
    def complete_booking(self):

        booking_id = self.get_selected_booking(
            self.owner_table
        )

        if booking_id is None:
            return

        confirm = messagebox.askyesno(
            "Complete Rental",
            "Mark this rental as completed?"
        )

        if not confirm:
            return

        success, message = (
            self.booking_service.complete_booking(
                booking_id
            )
        )

        if success:
            messagebox.showinfo("Bookings", message)
            self.load_bookings()

        else:
            messagebox.showerror("Bookings", message)
