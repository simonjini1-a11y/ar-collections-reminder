"""
Mocked mail sender, standing in for the production Outlook COM integration
(attaches to an already-running Outlook instance via GetObject, not a new
process — see README).
"""


class MockMailer:
    def __init__(self):
        self.sent = []

    def send(self, to_email: str, subject: str, body: str, attachment: str = None):
        self.sent.append({
            "to": to_email,
            "subject": subject,
            "body": body,
            "attachment": attachment,
        })
        return True
