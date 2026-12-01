# Hassan Hassoun
import tkinter as tk
from tkinter import ttk

from services.booking_service import BookingService
from patterns.singleton import SessionManager


class HistoryScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.booking_service = BookingService()
        self.user = SessionManager().get_user()

        self.create_widgets()
        self.load_history()

    # rental history management UI.
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Rental History",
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

       
        summary = tk.Frame(body, bg="#f1f5f9")
        summary.pack(fill="x", pady=(0, 15))

        self.total_label = self.create_summary(
            summary, "Total Reservations"
        )

        self.completed_label = self.create_summary(
            summary, "Completed Rentals"
        )

        self.spent_label = self.create_summary(
            summary, "Total Spent"
        )

        self.earned_label = self.create_summary(
            summary, "Total Earned"
        )

        # display rental history.
        panel = tk.Frame(
            body, bg="white", padx=15, pady=15
        )
        panel.pack(fill="both", expand=True)

        tk.Label(
            panel,
            text="Your Rental Records",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=10)

        columns = (
            "id", "vehicle", "role", "person",
            "start", "end", "total", "status", "payment"
        )

        self.table = ttk.Treeview(
            panel,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = [
            ("id", "ID", 40),
            ("vehicle", "Vehicle", 130),
            ("role", "Your Role", 75),
            ("person", "Other User", 120),
            ("start", "Start Date", 95),
            ("end", "End Date", 95),
            ("total", "Total", 80),
            ("status", "Status", 90),
            ("payment", "Payment", 80)
        ]

        for column, heading, width in headings:

            self.table.heading(column, text=heading)

            self.table.column(
                column,
                width=width,
                anchor="center"
            )

        self.table.tag_configure(
            "completed", background="#dcfce7"
        )

        self.table.tag_configure(
            "rejected", background="#fee2e2"
        )

        self.table.pack(
            fill="both", expand=True, pady=10
        )

        self.record_label = tk.Label(
            panel,
            text="",
            bg="white",
            fg="#64748b"
        )
        self.record_label.pack(pady=5)

        tk.Button(
            panel,
            text="Refresh History",
            command=self.load_history,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(pady=10, ipady=4)

    # creates a summary card for displaying statistics.
    def create_summary(self, parent, title):

        card = tk.Frame(
            parent, bg="white", padx=15, pady=15
        )

        card.pack(
            side="left", fill="both",
            expand=True, padx=5
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            bg="white",
            fg="#64748b"
        ).pack()

        value = tk.Label(
            card,
            text="0",
            font=("Arial", 20, "bold"),
            bg="white",
            fg="#2563eb"
        )

        value.pack(pady=5)

        return value

    # retrieves and displays the rental history
    def load_history(self):

        for item in self.table.get_children():
            self.table.delete(item)

        history = self.booking_service.get_rental_history()

        completed = 0
        spent = 0
        earned = 0

        for booking in history:

            if booking["owner_id"] == self.user["id"]:

                role = "Owner"
                person = booking["renter_name"]

                if booking["payment_status"] == "Paid":
                    earned += booking["total_price"]

            else:

                role = "Renter"
                person = booking["owner_name"]

                if booking["payment_status"] == "Paid":
                    spent += booking["total_price"]

            tags = ()

            if booking["status"] == "Completed":
                completed += 1
                tags = ("completed",)

            elif booking["status"] == "Rejected":
                tags = ("rejected",)

            self.table.insert(
                "",
                "end",
                values=(
                    booking["id"],
                    booking["make"] + " " + booking["model"],
                    role,
                    person,
                    booking["start_date"],
                    booking["end_date"],
                    f'${booking["total_price"]:.2f}',
                    booking["status"],
                    booking["payment_status"]
                ),
                tags=tags
            )

        
        self.total_label.config(text=str(len(history)))

        self.completed_label.config(text=str(completed))

        self.spent_label.config(
            text=f"${spent:.2f}"
        )

        self.earned_label.config(
            text=f"${earned:.2f}"
        )

        self.record_label.config(
            text=f"{len(history)} rental record(s) found."
        )
