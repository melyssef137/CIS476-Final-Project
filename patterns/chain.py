# Jawad
from services.auth_service import verify_password


class SecurityHandler:

    def __init__(self, question_number):
        self.question_number = question_number
        self.next_handler = None

    # Connect this handler to the next security question.
    def set_next(self, handler):
        self.next_handler = handler
        return handler

    # Check the answer before moving to the next handler.
    def handle(self, questions, answers):
        number = self.question_number - 1

        stored_answer = questions[number]["answer"]
        entered_answer = answers[number].strip().lower()

        if not verify_password(entered_answer, stored_answer):
            return False

        if self.next_handler is not None:
            return self.next_handler.handle(questions, answers)

        return True


class QuestionOneHandler(SecurityHandler):

    def __init__(self):
        super().__init__(1)


class QuestionTwoHandler(SecurityHandler):

    def __init__(self):
        super().__init__(2)


class QuestionThreeHandler(SecurityHandler):

    def __init__(self):
        super().__init__(3)


# Create the chain of three security questions.
def create_security_chain():
    first = QuestionOneHandler()
    second = QuestionTwoHandler()
    third = QuestionThreeHandler()

    first.set_next(second)
    second.set_next(third)

    return first