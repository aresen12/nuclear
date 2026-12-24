from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired


class EditForm(FlaskForm):
    email = StringField('username', validators=[DataRequired()])
    password = PasswordField('Старый пароль', default="")
    password_again = PasswordField('Новый пароль', default="")
    name = StringField('Имя пользователя', validators=[DataRequired()])
    submit = SubmitField('Сохранить')
