# Jawad
import tkinter as tk
from tkinter import messagebox
from services.auth_service import AuthService


class LoginScreen(tk.Frame):

    def __init__(self, parent, mediator):
        super().__init__(parent, bg="#f1f5f9")

        self.mediator = mediator
        self.auth = AuthService()

        self.create_widgets()

    # Create the login interface.
    def create_widgets(self):
        tk.Label(
            self,
            text="DriveShare",
            font=("Arial", 32, "bold"),
            bg="#f1f5f9",
            fg="#1e293b"
        ).pack(pady=(50, 5))

        tk.Label(
            self,
            text="Peer-to-Peer Car Rental Platform",
            font=("Arial", 12),
            bg="#f1f5f9",
            fg="#64748b"
        ).pack(pady=(0, 25))

        form = tk.Frame(self, bg="white", padx=40, pady=30)
        form.pack()

        tk.Label(
            form,
            text="Welcome Back",
            font=("Arial", 20, "bold"),
            bg="white"
        ).pack(pady=(0, 20))

        tk.Label(
            form, text="Email", bg="white"
        ).pack(anchor="w")

        self.email = tk.Entry(
            form, width=35, font=("Arial", 12)
        )
        self.email.pack(pady=(5, 15), ipady=5)

        tk.Label(
            form, text="Password", bg="white"
        ).pack(anchor="w")

        self.password = tk.Entry(
            form, width=35, show="*", font=("Arial", 12)
        )
        self.password.pack(pady=(5, 15), ipady=5)

        tk.Button(
            form,
            text="Login",
            command=self.login,
            bg="#2563eb",
            fg="white",
            font=("Arial", 11, "bold"),
            width=30,
            cursor="hand2"
        ).pack(pady=10, ipady=5)

        tk.Button(
            form,
            text="Create an Account",
            command=lambda: self.mediator.notify(
                "register_clicked"
            ),
            bg="white",
            fg="#2563eb",
            relief="flat",
            cursor="hand2"
        ).pack(pady=5)

        tk.Button(
            form,
            text="Forgot Password?",
            command=lambda: self.mediator.notify(
                "forgot_password"
            ),
            bg="white",
            fg="#64748b",
            relief="flat",
            cursor="hand2"
        ).pack()

    # Validate the user's login information.
    def login(self):
        email = self.email.get()
        password = self.password.get()

        if not email or not password:
            messagebox.showwarning(
                "Login", "Please fill in all fields."
            )
            return

        success, message = self.auth.login(email, password)

        if success:
            self.mediator.notify("login_success")
        else:
            messagebox.showerror("Login Failed", message)