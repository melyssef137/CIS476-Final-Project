# Hassan Hassoun
import tkinter as tk
from tkinter import ttk, messagebox

from services.review_service import ReviewService
from services.booking_service import BookingService
from patterns.singleton import SessionManager


class ReviewsScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.review_service = ReviewService()
        self.booking_service = BookingService()
        self.user = SessionManager().get_user()

        self.booking_options = {}

        self.create_widgets()
        self.load_reviews()

    
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Reviews and Ratings",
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

       
        self.average_label = tk.Label(
            body,
            font=("Arial", 18, "bold"),
            bg="#f1f5f9",
            fg="#d97706"
        )
        self.average_label.pack(anchor="w", pady=(0, 10))

       
        form = tk.Frame(
            body, bg="white", padx=15, pady=12
        )
        form.pack(fill="x")

        tk.Label(
            form,
            text="Leave a Review",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(anchor="w", pady=5)

        tk.Label(
            form,
            text="Select a Completed Rental",
            bg="white"
        ).pack(anchor="w")

        self.booking_box = ttk.Combobox(
            form,
            state="readonly",
            width=65
        )
        self.booking_box.pack(anchor="w", pady=5)

        tk.Label(
            form,
            text="Rating (1-5 Stars)",
            bg="white"
        ).pack(anchor="w")

        self.rating_box = ttk.Combobox(
            form,
            values=["1", "2", "3", "4", "5"],
            state="readonly",
            width=10
        )
        self.rating_box.set("5")
        self.rating_box.pack(anchor="w", pady=5)

        tk.Label(
            form,
            text="Comment",
            bg="white"
        ).pack(anchor="w")

        self.comment_entry = tk.Text(
            form,
            height=3,
            font=("Arial", 11),
            wrap="word"
        )
        self.comment_entry.pack(fill="x", pady=5)

        self.submit_button = tk.Button(
            form,
            text="Submit Review",
            command=self.submit_review,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        )
        self.submit_button.pack(anchor="e", pady=5)

        self.info_label = tk.Label(
            form,
            text="",
            bg="white",
            fg="#64748b"
        )
        self.info_label.pack(anchor="w")

        
        panel = tk.Frame(
            body, bg="white", padx=15, pady=10
        )
        panel.pack(fill="both", expand=True, pady=(15, 0))

        tk.Label(
            panel,
            text="Reviews Received",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=5)

        columns = ("id", "reviewer", "rating", "comment")

        self.table = ttk.Treeview(
            panel,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=5
        )

        headings = [
            ("id", "ID", 45),
            ("reviewer", "Reviewer", 180),
            ("rating", "Rating", 100),
            ("comment", "Comment", 500)
        ]

        for column, heading, width in headings:

            self.table.heading(column, text=heading)

            self.table.column(
                column,
                width=width,
                anchor="w" if column == "comment" else "center"
            )

        self.table.pack(fill="both", expand=True, pady=5)

        self.table.bind(
            "<<TreeviewSelect>>", self.view_review
        )

        self.review_label = tk.Label(
            panel,
            text="Select a review to read it.",
            bg="white",
            fg="#1e293b",
            wraplength=850,
            justify="left"
        )
        self.review_label.pack(fill="x", pady=5)

        tk.Button(
            panel,
            text="Refresh",
            command=self.load_reviews,
            bg="#64748b",
            fg="white",
            cursor="hand2"
        ).pack(pady=5)

   
    def load_eligible_bookings(self):

        self.booking_options.clear()

        history = self.booking_service.get_rental_history()

        for booking in history:

            if booking["status"] != "Completed":
                continue

            if booking["payment_status"] != "Paid":
                continue

            if booking["owner_id"] == self.user["id"]:
                person = booking["renter_name"]
            else:
                person = booking["owner_name"]

            option = (
                f'#{booking["id"]} - '
                f'{booking["make"]} {booking["model"]}'
                f' - Review {person}'
            )

            self.booking_options[option] = booking["id"]

        options = list(self.booking_options.keys())

        self.booking_box.config(values=options)

        if options:

            self.booking_box.current(0)

            self.submit_button.config(state="normal")

            self.info_label.config(
                text="You can submit one review per rental."
            )

        else:

            self.booking_box.set("")

            self.submit_button.config(state="disabled")

            self.info_label.config(
                text="No completed and paid rentals available."
            )

    
    def load_reviews(self):

        self.load_eligible_bookings()

        for item in self.table.get_children():
            self.table.delete(item)

        reviews = self.review_service.get_reviews(
            self.user["id"]
        )

        average = self.review_service.get_average_rating(
            self.user["id"]
        )

        if reviews:

            self.average_label.config(
                text=(
                    f"Average Rating: {average:.1f}/5"
                    f" ({len(reviews)} reviews)"
                )
            )

        else:

            self.average_label.config(
                text="Average Rating: No reviews yet"
            )

        self.review_label.config(
            text="Select a review to read it."
        )

        for review in reviews:

            self.table.insert(
                "",
                "end",
                values=(
                    review["id"],
                    review["reviewer_name"],
                    f'{review["rating"]}/5',
                    review["comment"]
                )
            )

        if not reviews:

            self.review_label.config(
                text="You have not received any reviews yet."
            )

    
    def submit_review(self):

        selected = self.booking_box.get()

        if selected not in self.booking_options:

            messagebox.showwarning(
                "Reviews",
                "Please select a completed rental."
            )
            return

        booking_id = self.booking_options[selected]

        rating = int(self.rating_box.get())

        comment = self.comment_entry.get(
            "1.0", tk.END
        ).strip()

        if not comment:

            messagebox.showwarning(
                "Reviews",
                "Please enter a review comment."
            )
            return

        success, message = self.review_service.add_review(
            booking_id, rating, comment
        )

        if success:

            messagebox.showinfo("Reviews", message)

            self.comment_entry.delete("1.0", tk.END)

            self.rating_box.set("5")

            self.load_reviews()

        else:

            messagebox.showerror("Reviews", message)

   
    def view_review(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.review_label.config(
            text=f"{values[1]} - {values[2]}\n{values[3]}"
        )
