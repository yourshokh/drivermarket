from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Optional, Length

class InquiryForm(FlaskForm):
    contact_name = StringField("Your name", validators=[DataRequired(), Length(max=120)])
    contact_email = StringField("Your email", validators=[DataRequired(), Email(), Length(max=120)])
    contact_phone = StringField("Phone (optional)", validators=[Optional(), Length(max=50)])
    message = TextAreaField("Message (optional)", validators=[Optional(), Length(max=3000)])
    submit = SubmitField("Contact Admin")
