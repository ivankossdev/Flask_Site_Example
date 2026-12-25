import smtplib
import ssl
from email.message import EmailMessage

from flask import current_app


def _login(smtp):
    username = current_app.config['SMTP_USERNAME']
    password = current_app.config['SMTP_PASSWORD']
    if username:
        smtp.login(username, password)


def send_lead_notification(*, name, email, phone, message):
    host = current_app.config['SMTP_HOST'].strip()
    recipient = current_app.config['LEAD_EMAIL_TO'].strip()
    if not host or not recipient:
        return False

    email_message = EmailMessage()
    email_message['From'] = current_app.config['LEAD_EMAIL_FROM']
    email_message['To'] = recipient
    email_message['Reply-To'] = email
    email_message['Subject'] = 'Новая заявка с сайта MySite'

    lines = [
        f'Имя: {name}',
        f'Email: {email}',
        f'Телефон: {phone or "не указан"}',
        '',
        'Сообщение:',
        message,
    ]
    email_message.set_content('\n'.join(lines))

    port = current_app.config['SMTP_PORT']
    timeout = current_app.config['SMTP_TIMEOUT']
    context = ssl.create_default_context()

    if current_app.config['SMTP_USE_SSL']:
        with smtplib.SMTP_SSL(host, port, timeout=timeout, context=context) as smtp:
            _login(smtp)
            smtp.send_message(email_message)
    else:
        with smtplib.SMTP(host, port, timeout=timeout) as smtp:
            smtp.ehlo()
            if current_app.config['SMTP_USE_TLS']:
                smtp.starttls(context=context)
                smtp.ehlo()
            _login(smtp)
            smtp.send_message(email_message)

    return True
