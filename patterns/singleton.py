# Jawad
class SessionManager:
    _instance = None

    # Make sure only one instance of SessionManager exists.
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.current_user = None

        return cls._instance

    # Store the logged-in user.
    def login(self, user):
        self.current_user = user

    # Remove the current user from the session.
    def logout(self):
        self.current_user = None

    # Return the current user.
    def get_user(self):
        return self.current_user

    # Check if a user is logged in.
    def is_logged_in(self):
        return self.current_user is not None