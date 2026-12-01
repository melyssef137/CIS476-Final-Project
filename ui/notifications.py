# Hassan Hassoun
import tkinter as tk
from tkinter import ttk, messagebox

from services.notification_service import NotificationService


class NotificationsScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.notification_service = NotificationService()

        self.create_widgets()
        self.load_notifications()

    
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Notifications",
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

        body = tk.Frame(
            self, bg="#f1f5f9"
        )
        body.pack(
            fill="both", expand=True, padx=20, pady=15
        )

        
        self.count_label = tk.Label(
            body,
            font=("Arial", 16, "bold"),
            bg="#f1f5f9",
            fg="#2563eb"
        )
        self.count_label.pack(anchor="w", pady=10)

        panel = tk.Frame(
            body, bg="white", padx=15, pady=15
        )
        panel.pack(fill="both", expand=True)

        tk.Label(
            panel,
            text="Your Notifications",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=10)

        
        columns = ("id", "message", "status")

        self.table = ttk.Treeview(
            panel,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = [
            ("id", "ID", 50),
            ("message", "Notification", 650),
            ("status", "Status", 100)
        ]

        for column, heading, width in headings:

            self.table.heading(column, text=heading)

            self.table.column(
                column,
                width=width,
                anchor="w" if column == "message" else "center"
            )

        self.table.tag_configure(
            "unread", background="#dbeafe"
        )

        self.table.pack(
            fill="both", expand=True, pady=10
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.view_notification
        )

        
        self.message_label = tk.Label(
            panel,
            text="Select a notification to view it.",
            bg="white",
            fg="#1e293b",
            wraplength=850,
            justify="left"
        )
        self.message_label.pack(
            fill="x", pady=10
        )

        buttons = tk.Frame(panel, bg="white")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Mark All as Read",
            command=self.mark_all_read,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=4)

        tk.Button(
            buttons,
            text="Refresh",
            command=self.load_notifications,
            bg="#64748b",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5, ipady=4)

   
    def load_notifications(self):

        for item in self.table.get_children():
            self.table.delete(item)

        notifications = (
            self.notification_service.get_notifications()
        )

        unread_count = (
            self.notification_service.get_unread_count()
        )

        self.count_label.config(
            text=f"Unread Notifications: {unread_count}"
        )

        self.message_label.config(
            text="Select a notification to view it."
        )

        for notification in notifications:

            if notification["is_read"]:
                status = "Read"
                tags = ()
            else:
                status = "Unread"
                tags = ("unread",)

            self.table.insert(
                "",
                "end",
                values=(
                    notification["id"],
                    notification["message"],
                    status
                ),
                tags=tags
            )

        if not notifications:
            self.message_label.config(
                text="You have no notifications."
            )

    
    def view_notification(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.message_label.config(
            text=values[1]
        )

    
    def mark_all_read(self):

        success = (
            self.notification_service.mark_all_as_read()
        )

        if success:

            self.load_notifications()

            messagebox.showinfo(
                "Notifications",
                "All notifications marked as read."
            )

        else:

            messagebox.showerror(
                "Notifications",
                "Unable to update notifications."
            )
