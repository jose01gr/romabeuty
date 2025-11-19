# myapp/resend_email_backend.py
import resend
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

class ResendEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        resend.api_key = settings.RESEND_API_KEY  # Usa la clave API desde settings.py
        for message in email_messages:
            for recipient in message.to:
                resend.Emails.send({
                    "from": "Acme <onboarding@resend.dev>",
                    "to": recipient,
                    "subject": message.subject,
                    "html": message.body,
                })
        return len(email_messages)