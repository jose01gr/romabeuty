import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_verification_email(to_email: str, subject: str, body: str):
    # Configuración de Gmail SMTP
    smtp_server = 'smtp.gmail.com'
    smtp_port = 587
    gmail_user = 'gonzalez.jose2001g@gmail.com'  # Cambia por tu correo
    gmail_password = 'pqux lanj hywc pcrt'  # Usa una contraseña de aplicación

    msg = MIMEMultipart()
    msg['From'] = gmail_user
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f'Error enviando email: {e}')
        return False
