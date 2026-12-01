# Hassan Hassoun
class UIMediator:

    def __init__(self, root):
        self.root = root
        self.screens = {}
        self.current_screen = None

    # register a screen with the mediator.
    def register_screen(self, name, screen):
        self.screens[name] = screen

    # switch to a different screen.
    def show_screen(self, name):
        if name not in self.screens:
            return

        if self.current_screen is not None:
            self.current_screen.destroy()

        screen = self.screens[name]

        self.current_screen = screen(self.root, self)
        self.current_screen.pack(fill="both", expand=True)

    # handle events from screens and perform actions accordingly.
    def notify(self, event):
        if event == "login_success":
            self.show_screen("dashboard")

        elif event == "register_clicked":
            self.show_screen("register")

        elif event == "back_to_login":
            self.show_screen("login")

        elif event == "logout":
            self.show_screen("login")

        elif event == "forgot_password":
            self.show_screen("recovery")

        elif event == "back_to_dashboard":
            self.show_screen("dashboard")

        elif event in self.screens:
            self.show_screen(event)