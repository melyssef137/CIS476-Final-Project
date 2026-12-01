# Jawad
import tkinter as tk
from tkinter import messagebox
from services.auth_service import AuthService


class RecoveryScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.auth = AuthService()
        self.answers = []
        self.recovery_email = None

        self.create_widgets()

    # Create the password recovery screen.
    def create_widgets(self):

        tk.Label(
            self,
            text="Password Recovery",
            font=("Arial", 26, "bold"),
            bg="#f1f5f9",
            fg="#1e293b"
        ).pack(pady=20)

        self.form = tk.Frame(
            self, bg="white", padx=35, pady=20
        )
        self.form.pack()

        tk.Label(
            self.form,
            text="Enter your registered email",
            font=("Arial", 12),
            bg="white"
        ).pack(pady=5)

        self.email = tk.Entry(
            self.form, width=40, font=("Arial", 11)
        )
        self.email.pack(pady=5, ipady=4)

        tk.Button(
            self.form,
            text="Load Security Questions",
            command=self.load_questions,
            bg="#2563eb",
            fg="white",
            cursor="hand2"
        ).pack(pady=10, ipady=4)

        self.question_frame = tk.Frame(
            self.form, bg="white"
        )
        self.question_frame.pack(fill="x")

        tk.Button(
            self.form,
            text="Back to Login",
            command=lambda: self.mediator.notify(
                "back_to_login"
            ),
            bg="white",
            fg="#2563eb",
            relief="flat",
            cursor="hand2"
        ).pack(pady=10)

    # Retrieve the user's three security questions.
    def load_questions(self):

        email = self.email.get().strip().lower()

        if not email:
            messagebox.showwarning(
                "Recovery", "Please enter your email."
            )
            return

        # Clear previously displayed questions.
        for widget in self.question_frame.winfo_children():
            widget.destroy()

        self.answers = []
        self.recovery_email = None

        questions = self.auth.get_security_questions(email)

        if not questions or len(questions) != 3:
            messagebox.showerror(
                "Recovery", "Unable to load security questions."
            )
            return

        self.recovery_email = email

        for question in questions:

            # Support questions returned as text or database rows.
            if not isinstance(question, str):
                question = question["question"]

            tk.Label(
                self.question_frame,
                text=question,
                bg="white",
                font=("Arial", 10)
            ).pack(anchor="w", pady=(8, 3))

            answer = tk.Entry(
                self.question_frame,
                width=40,
                show="*"
            )
            answer.pack(fill="x", ipady=3)

            self.answers.append(answer)

        tk.Label(
            self.question_frame,
            text="New Password",
            bg="white"
        ).pack(anchor="w", pady=(15, 3))

        self.password = tk.Entry(
            self.question_frame, show="*", width=40
        )
        self.password.pack(fill="x", ipady=3)

        tk.Label(
            self.question_frame,
            text="Confirm New Password",
            bg="white"
        ).pack(anchor="w", pady=(10, 3))

        self.confirm = tk.Entry(
            self.question_frame, show="*", width=40
        )
        self.confirm.pack(fill="x", ipady=3)

        tk.Button(
            self.question_frame,
            text="Reset Password",
            command=self.reset_password,
            bg="#2563eb",
            fg="white",
            font=("Arial", 11, "bold"),
            cursor="hand2"
        ).pack(fill="x", pady=15, ipady=5)

    # Verify the answers and reset the password.
    def reset_password(self):

        answers = [
            entry.get().strip() for entry in self.answers
        ]

        password = self.password.get()
        confirm = self.confirm.get()

        if self.email.get().strip().lower() != self.recovery_email:
            messagebox.showwarning(
                "Recovery", "Please reload your security questions."
            )
            return

        if not all(answers) or not password:
            messagebox.showwarning(
                "Recovery", "Please fill in all fields."
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Recovery", "Passwords do not match."
            )
            return

        success, message = self.auth.reset_password(
            self.recovery_email, answers, password
        )

        if success:
            messagebox.showinfo("Recovery", message)
            self.mediator.notify("back_to_login")

        else:
            messagebox.showerror("Recovery Failed", message)