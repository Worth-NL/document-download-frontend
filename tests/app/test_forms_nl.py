import pytest
from werkzeug.datastructures import MultiDict

from app.forms import EmailAddressForm


@pytest.mark.parametrize(
    "email_address,error",
    [
        ("invalid_email", "Geen geldig e-mailadres"),
        ("", "Vul uw e-mailadres in"),
    ],
)
def test_email_address_form_validates(client, email_address, error):
    form = EmailAddressForm(formdata=MultiDict([("email_address", email_address)]))

    form.validate()

    assert form.email_address.errors == [error]


@pytest.mark.parametrize("token", [{}, {"csrf_token": "not a token"}])
def test_a_missing_or_wrong_form_token_is_explained_in_dutch(app_, token):
    app_.config["WTF_CSRF_ENABLED"] = True
    try:
        with app_.test_request_context(method="POST", data={"email_address": "test@example.com", **token}):
            form = EmailAddressForm()

            assert not form.validate_on_submit()
    finally:
        app_.config["WTF_CSRF_ENABLED"] = False

    assert form.errors == {"csrf_token": ["Uw sessie is verlopen. Probeer het opnieuw."]}
