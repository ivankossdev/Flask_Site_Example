from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email as EmailValidator, Length, Optional


class ContactForm(FlaskForm):
    name = StringField(
        'Имя',
        validators=[
            DataRequired('Укажите имя.'),
            Length(min=2, max=80, message='Имя должно содержать от 2 до 80 символов.'),
        ],
        render_kw={
            'autocomplete': 'name',
            'placeholder': 'Как к вам обращаться',
            'aria-describedby': 'name-errors',
        },
    )
    email = EmailField(
        'Email',
        validators=[
            DataRequired('Укажите email для ответа.'),
            EmailValidator('Укажите корректный email.'),
            Length(max=120, message='Email не должен быть длиннее 120 символов.'),
        ],
        render_kw={
            'autocomplete': 'email',
            'placeholder': 'you@example.com',
            'aria-describedby': 'email-errors',
        },
    )
    phone = StringField(
        'Телефон',
        validators=[
            Optional(),
            Length(max=30, message='Телефон не должен быть длиннее 30 символов.'),
        ],
        render_kw={
            'type': 'tel',
            'autocomplete': 'tel',
            'placeholder': '+7 900 000-00-00',
            'aria-describedby': 'phone-errors',
        },
    )
    message = TextAreaField(
        'Расскажите о задаче',
        validators=[
            DataRequired('Опишите задачу.'),
            Length(
                min=10,
                max=2000,
                message='Сообщение должно содержать от 10 до 2000 символов.',
            ),
        ],
        render_kw={
            'rows': 6,
            'placeholder': 'Что нужно сделать, какие сроки и ориентиры по бюджету?',
            'aria-describedby': 'message-errors',
        },
    )
    submit = SubmitField('Отправить заявку')
