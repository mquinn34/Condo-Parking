from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField,DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


class RegisterForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    unit = StringField("Unit Number", validators=[DataRequired(), Length(max=10)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Log in")


class ProfileForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    unit = StringField("Unit Number", validators=[DataRequired(), Length(max=10)])
    submit = SubmitField("Save changes")   

class PasswordForm(FlaskForm):
    new_password = PasswordField("New password", validators=[Optional(), Length(min=6)])
    confirm = PasswordField("Confirm password", validators=[EqualTo("new_password")])
    submit_pw = SubmitField("Update password")

class ReserveForm(FlaskForm):
    start_date  = DateField("Start Date", format="%Y-%m-%d", validators=[DataRequired()])
    end_date = DateField("End Date",   format="%Y-%m-%d", validators=[DataRequired()])
    car_make = StringField("Car Make", validators=[DataRequired(), Length(max=50)])
    car_model = StringField("Car Model", validators=[DataRequired(), Length(max=50)])
    car_color = StringField("Car Color", validators=[DataRequired(), Length(max=50)])
    car_plate = StringField("State Plates", validators=[DataRequired(),Length(max=50)])
    submit = SubmitField ("Reserve")