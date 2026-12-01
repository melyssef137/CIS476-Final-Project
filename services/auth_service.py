# Jawad
import hashlib
import sqlite3

from database import get_connection
from patterns.singleton import SessionManager


# Hash passwords and security answers before storing them.
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Compare the entered password with the stored password.
def verify_password(password, stored_password):
    return hash_password(password) == stored_password


class AuthService:

    # Register a new user and save their security questions.
    def register(self, name, email, password, questions):
        name = name.strip()
        email = email.strip().lower()

        if not name or not email or not password:
            return False, "Please fill in all fields."

        if "@" not in email:
            return False, "Enter a valid email address."

        if len(password) < 8:
            return False, "Password must be at least 8 characters."

        if len(questions) != 3:
            return False, "Three security questions are required."

        for question, answer in questions:
            if not question.strip() or not answer.strip():
                return False, "Complete all security questions."

        if len(set(q.strip().lower() for q, a in questions)) != 3:
            return False, "Choose three different questions."

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
            """, (name, email, hash_password(password)))

            user_id = cursor.lastrowid

            # Save the three security questions.
            for number, (question, answer) in enumerate(questions, 1):
                cursor.execute("""
                    INSERT INTO security_questions
                    (user_id, question_number, question, answer)
                    VALUES (?, ?, ?, ?)
                """, (
                    user_id,
                    number,
                    question,
                    hash_password(answer.strip().lower())
                ))

            conn.commit()
            return True, "Registration successful!"

        except sqlite3.IntegrityError:
            conn.rollback()
            return False, "Email already registered."

        finally:
            conn.close()

    # Check the user's email and password.
    def login(self, email, password):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email.strip().lower(),))

        user = cursor.fetchone()
        conn.close()

        if user is None:
            return False, "Invalid email or password."

        if not verify_password(password, user["password"]):
            return False, "Invalid email or password."

        # Save the logged-in user using Singleton.
        session = SessionManager()

        session.login({
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        })

        return True, "Login successful!"

    # End the current user session.
    def logout(self):
        SessionManager().logout()
    
    # Retrieve the user's security questions.
    def get_security_questions(self, email):
        conn = get_connection()

        questions = conn.execute("""
            SELECT security_questions.question
            FROM security_questions
            JOIN users ON users.id = security_questions.user_id
            WHERE users.email = ?
            ORDER BY question_number
        """, (email.strip().lower(),)).fetchall()

        conn.close()

        return [row["question"] for row in questions]

    # Reset the password after checking all three answers.
    def reset_password(self, email, answers, new_password):
        from patterns.chain import create_security_chain

        if len(new_password) < 8:
            return False, "Password must be at least 8 characters."

        if len(answers) != 3:
            return False, "Answer all three security questions."

        conn = get_connection()

        try:
            user = conn.execute("""
                SELECT id FROM users WHERE email = ?
            """, (email.strip().lower(),)).fetchone()

            if user is None:
                return False, "User not found."

            questions = conn.execute("""
                SELECT * FROM security_questions
                WHERE user_id = ?
                ORDER BY question_number
            """, (user["id"],)).fetchall()

            if len(questions) != 3:
                return False, "Security questions are missing."

            # Verify the answers using Chain of Responsibility.
            chain = create_security_chain()

            if not chain.handle(questions, answers):
                return False, "Incorrect security answers."

            conn.execute("""
                UPDATE users
                SET password = ?
                WHERE id = ?
            """, (hash_password(new_password), user["id"]))

            conn.commit()

            return True, "Password reset successful!"

        finally:
            conn.close()

