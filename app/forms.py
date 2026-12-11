from flask import render_template
from flask_wtf import FlaskForm as Form
from markupsafe import Markup
from notifications_utils.formatters import strip_all_whitespace
from notifications_utils.recipient_validation.email_address import validate_email_address
from notifications_utils.recipient_validation.errors import InvalidEmailError
from wtforms import StringField, ValidationError
from wtforms.validators import DataRequired

from app.overrides_nl.copy import (
    CSRF_ERROR_MESSAGE,
    EMAIL_ADDRESS_INVALID_MESSAGE,
    EMAIL_ADDRESS_LABEL,
    EMAIL_ADDRESS_REQUIRED_MESSAGE,
    FIELD_ERROR_PREFIX,
)


class ValidEmail:
    message = EMAIL_ADDRESS_INVALID_MESSAGE

    def __call__(self, form, field):
        if not field.data:
            return

        try:
            validate_email_address(field.data)
        except InvalidEmailError as e:
            raise ValidationError(self.message) from e


class EmailAddressField(StringField):
    def widget(self, field, **kwargs):
        if field.errors:
            error_message = {"text": field.errors[0], "visuallyHiddenText": FIELD_ERROR_PREFIX}
        else:
            error_message = None

        params = {
            "id": self.id,
            "name": self.name,
            "type": "email",
            "errorMessage": error_message,
            "label": {
                "text": EMAIL_ADDRESS_LABEL,
                "for": self.id,
            },
            "spellcheck": False,
            "autocomplete": "email",
            "value": field.data,
        }
        return Markup(render_template("components/govuk_input.html", params=params))


class EmailAddressForm(Form):
    email_address = EmailAddressField(
        EMAIL_ADDRESS_LABEL,
        validators=[DataRequired(EMAIL_ADDRESS_REQUIRED_MESSAGE), ValidEmail()],
        filters=[strip_all_whitespace],
    )

    def validate(self, *args, **kwargs):
        valid = super().validate(*args, **kwargs)
        # Flask-WTF words its token errors in English
        csrf_token = self._fields.get("csrf_token")
        if csrf_token and csrf_token.errors:
            csrf_token.errors = [CSRF_ERROR_MESSAGE]
        return valid
