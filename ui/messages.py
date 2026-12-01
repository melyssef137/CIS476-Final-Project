# Hassan Hassoun
import tkinter as tk
from tkinter import ttk, messagebox

from services.message_service import MessageService


class MessagesScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.message_service = MessageService()

        self.create_widgets()
        self.load_messages()

    # creates the messaging interface.
    def create_widgets(self):

        header = tk.Frame(self, bg="#1e293b")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Messages",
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

        
        compose = tk.Frame(
            body, bg="white", padx=15, pady=12
        )
        compose.pack(fill="x")

        tk.Label(
            compose,
            text="Send a Message",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(anchor="w", pady=5)

        tk.Label(
            compose,
            text="Recipient Email",
            bg="white"
        ).pack(anchor="w")

        self.email_entry = tk.Entry(compose, width=45)
        self.email_entry.pack(anchor="w", pady=5, ipady=3)

        tk.Label(
            compose,
            text="Message",
            bg="white"
        ).pack(anchor="w")

        self.message_entry = tk.Text(
            compose,
            height=3,
            font=("Arial", 11),
            wrap="word"
        )
        self.message_entry.pack(fill="x", pady=5)

        tk.Button(
            compose,
            text="Send Message",
            command=self.send_message,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(anchor="e", pady=5, ipady=3)

        # inbox and sent messages tabs.
        mailbox = tk.Frame(body, bg="white", padx=10, pady=10)
        mailbox.pack(fill="both", expand=True, pady=15)

        notebook = ttk.Notebook(mailbox)
        notebook.pack(fill="both", expand=True)

        inbox_frame = tk.Frame(notebook, bg="white")
        sent_frame = tk.Frame(notebook, bg="white")

        notebook.add(inbox_frame, text="Inbox")
        notebook.add(sent_frame, text="Sent Messages")

        self.inbox_table = self.create_table(
            inbox_frame, "Sender"
        )

        self.sent_table = self.create_table(
            sent_frame, "Recipient"
        )

        self.inbox_table.bind(
            "<<TreeviewSelect>>", self.read_message
        )

        self.sent_table.bind(
            "<<TreeviewSelect>>", self.view_sent_message
        )

        # display the selected message content.
        self.message_label = tk.Label(
            mailbox,
            text="Select a message to read it.",
            bg="white",
            fg="#1e293b",
            wraplength=850,
            justify="left"
        )
        self.message_label.pack(
            fill="x", anchor="w", pady=8
        )

        buttons = tk.Frame(mailbox, bg="white")
        buttons.pack()

        tk.Button(
            buttons,
            text="Reply",
            command=self.reply,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Refresh",
            command=self.load_messages,
            bg="#64748b",
            fg="white",
            cursor="hand2"
        ).pack(side="left", padx=5)

    
    def create_table(self, parent, person_heading):

        columns = (
            "id", "person", "email", "message", "status"
        )

        table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=5
        )

        headings = [
            ("id", "ID", 40),
            ("person", person_heading, 130),
            ("email", "Email", 180),
            ("message", "Message", 320),
            ("status", "Status", 80)
        ]

        for column, heading, width in headings:

            table.heading(column, text=heading)

            table.column(
                column,
                width=width,
                anchor="center"
            )

        table.pack(
            fill="both", expand=True, padx=5, pady=5
        )

        return table

    # recieved messages 
    def load_messages(self):

        for item in self.inbox_table.get_children():
            self.inbox_table.delete(item)

        for item in self.sent_table.get_children():
            self.sent_table.delete(item)

        self.message_label.config(
            text="Select a message to read it."
        )

        for message in self.message_service.get_inbox():

            status = "Read" if message["is_read"] else "Unread"

            self.inbox_table.insert(
                "",
                "end",
                values=(
                    message["id"],
                    message["sender_name"],
                    message["sender_email"],
                    message["message"],
                    status
                )
            )

        for message in self.message_service.get_sent_messages():

            status = "Read" if message["is_read"] else "Sent"

            self.sent_table.insert(
                "",
                "end",
                values=(
                    message["id"],
                    message["receiver_name"],
                    message["receiver_email"],
                    message["message"],
                    status
                )
            )

    # send a message to another user 
    def send_message(self):

        email = self.email_entry.get().strip()

        message = self.message_entry.get(
            "1.0", tk.END
        ).strip()

        if not email or not message:
            messagebox.showwarning(
                "Messages",
                "Enter a recipient email and message."
            )
            return

        success, result = self.message_service.send_message(
            email, message
        )

        if success:
            messagebox.showinfo("Messages", result)

            self.email_entry.delete(0, tk.END)
            self.message_entry.delete("1.0", tk.END)

            self.load_messages()

        else:
            messagebox.showerror("Messages", result)

    # display the selected message content.
    def read_message(self, event):

        selected = self.inbox_table.selection()

        if not selected:
            return

        item = selected[0]

        values = list(
            self.inbox_table.item(item, "values")
        )

        message_id = int(values[0])

        if values[4] == "Unread":

            if self.message_service.mark_as_read(message_id):
                values[4] = "Read"

                self.inbox_table.item(
                    item, values=values
                )

        self.message_label.config(
            text=f"From: {values[1]}\n\n{values[3]}"
        )

    # preview the content of a sent message.
    def view_sent_message(self, event):

        selected = self.sent_table.selection()

        if not selected:
            return

        values = self.sent_table.item(
            selected[0], "values"
        )

        self.message_label.config(
            text=f"To: {values[1]}\n\n{values[3]}"
        )

    
    def reply(self):

        selected = self.inbox_table.selection()

        if not selected:
            messagebox.showwarning(
                "Messages",
                "Select a message from your inbox first."
            )
            return

        values = self.inbox_table.item(
            selected[0], "values"
        )

        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, values[2])

        self.message_entry.focus_set()
