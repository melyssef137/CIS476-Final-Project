# Jawad
import tkinter as tk
from tkinter import messagebox, ttk
from services.auth_service import AuthService


class RegisterScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.auth = AuthService()

        self.create_widgets()

    # Create the registration form.
    def create_widgets(self):

        tk.Label(
            self,
            text="Create an Account",
            font=("Arial", 26, "bold"),
            bg="#f1f5f9",
            fg="#1e293b"
        ).pack(pady=15)

        form = tk.Frame(self, bg="white", padx=30, pady=15)
        form.pack()

        self.entries = {}

        fields = [
            "Full Name",
            "Email",
            "Password",
            "Confirm Password"
        ]

        # Create the basic registration fields.
        for i, field in enumerate(fields):

            tk.Label(
                form, text=field, bg="white"
            ).grid(
                row=i, column=0,
                sticky="w", pady=7
            )

            entry = tk.Entry(
                form, width=40, font=("Arial", 11)
            )

            if "Password" in field:
                entry.config(show="*")

            entry.grid(
                row=i, column=1,
                padx=15, pady=7, ipady=3
            )

            self.entries[field] = entry

        tk.Label(
            form,
            text="Security Questions",
            font=("Arial", 14, "bold"),
            bg="white"
        ).grid(
            row=4, column=0,
            columnspan=2, pady=15
        )

        questions = [
            "What is your favorite color?",
            "What city were you born in?",
            "What is your favorite food?",
            "What was your first pet's name?",
            "What is your favorite sport?",
            "What was your first car?"
        ]

        self.questions = []
        self.answers = []

        # Create three security question fields.
        for i in range(3):

            question = ttk.Combobox(
                form,
                values=questions,
                state="readonly",
                width=38
            )

            question.current(i)

            question.grid(
                row=5 + i * 2,
                column=0,
                columnspan=2,
                sticky="ew",
                pady=3
            )

            answer = tk.Entry(
                form, width=40, show="*"
            )

            answer.grid(
                row=6 + i * 2,
                column=0,
                columnspan=2,
                sticky="ew",
                pady=(3, 8),
                ipady=3
            )

            self.questions.append(question)
            self.answers.append(answer)

        tk.Button(
            form,
            text="Register",
            command=self.register,
            bg="#2563eb",
            fg="white",
            font=("Arial", 11, "bold"),
            width=30,
            cursor="hand2"
        ).grid(
            row=11, column=0,
            columnspan=2, pady=10, ipady=5
        )

        tk.Button(
            form,
            text="Back to Login",
            command=lambda: self.mediator.notify(
                "back_to_login"
            ),
            bg="white",
            fg="#2563eb",
            relief="flat",
            cursor="hand2"
        ).grid(
            row=12, column=0,
            columnspan=2
        )

    # Validate and register the new user.
    def register(self):

        name = self.entries["Full Name"].get().strip()
        email = self.entries["Email"].get().strip()
        password = self.entries["Password"].get()
        confirm = self.entries["Confirm Password"].get()

        if not name or not email or not password:
            messagebox.showwarning(
                "Registration",
                "Please fill in all fields."
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Registration",
                "Passwords do not match."
            )
            return

        security_questions = []

        for i in range(3):

            question = self.questions[i].get()
            answer = self.answers[i].get().strip()

            if not answer:
                messagebox.showwarning(
                    "Registration",
                    "Please answer all security questions."
                )
                return

            security_questions.append(
                (question, answer)
            )

        selected = [
            question.get() for question in self.questions
        ]

        if len(set(selected)) != 3:
            messagebox.showwarning(
                "Registration",
                "Please select three different questions."
            )
            return

        success, message = self.auth.register(
            name, email, password, security_questions
        )

        if success:
            messagebox.showinfo("Registration", message)

            self.mediator.notify("back_to_login")

        else:
            messagebox.showerror("Registration Failed", message)