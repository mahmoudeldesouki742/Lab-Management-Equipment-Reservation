import Config
import re
from logic.exceptions import ValidationError
from datetime import datetime

def validate_required(value, field_name):
    """Validate that a required value is not empty."""

    if value is None or (isinstance(value, str) and not value.strip()):
        # Reject missing or empty values.
        raise ValidationError(f"{field_name} is required.")
    # Return the cleaned string value.
    return value.strip() if isinstance(value, str) else value

def validate_length(value, field_name, min_len=1, max_len=255):
    """Validate the length of a text value."""

    # Ensure that the value is a string.
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a text.")

    # Remove leading and trailing whitespace.
    value = value.strip()

    # Check the minimum length.
    if len(value) < min_len:
        raise ValidationError(
            f"{field_name} must contain at least {min_len} characters."
        )

    # Check the maximum length.
    if len(value) > max_len:
        raise ValidationError(
            f"{field_name} must not exceed {max_len} characters."
        )

    # Return the cleaned value.
    return value

def validate_choice(value, allowed, field_name):
    """Validate that a value belongs to the allowed choices."""

    # Remove leading and trailing whitespace.
    if isinstance(value, str):
        value = value.strip()

    # Check whether the value is allowed.
    if value not in allowed:
        raise ValidationError(
            f"{field_name} must be one of: {', '.join(map(str, allowed))}."
        )

    # Return the validated value.
    return value

def validate_positive_int(value, field_name):
    """Validate that a value is a positive integer."""

    # Reject boolean values and unsupported types.
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValidationError(f"{field_name} must be a positive integer.")

    # Convert the value to an integer.
    try:
        value = int(value)
    except ValueError:
        raise ValidationError(f"{field_name} must be a positive integer.")

    # Ensure the integer is greater than zero.
    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")

    # Return the validated integer.
    return value

def parse_datetime(value, field_name):
    """Parse a datetime string using the configured format."""

    # Ensure the value is a string.
    if not isinstance(value, str):
        raise ValidationError(
            f"{field_name} must be a valid date and time."
        )

    # Remove leading and trailing whitespace.
    value = value.strip()

    # Convert the string into a datetime object.
    try:
        return datetime.strptime(value, Config.DATETIME_FORMAT)
    except ValueError:
        raise ValidationError(
            f"{field_name} must match this format: {Config.DATETIME_FORMAT}."
        ) from None

def validate_date_range(start, end):
    """Validate that the end date is after the start date."""

    # Ensure the end date is later than the start date.
    if end <= start:
        raise ValidationError("End date must be after start date.")

def validate_username(value):
    """Validate a username's length and allowed characters."""

    # Check that the username is not empty.
    value = validate_required(value, "Username")

    # Check that the username length is between 3 and 30.
    value = validate_length(
        value,
        "Username",
        min_len=3,
        max_len=30
    )

    # Allow only English letters, digits, and underscores.
    if not re.fullmatch(r"[A-Za-z0-9_]+", value):
        raise ValidationError(
            "Username can contain only letters, numbers, and underscores."
        )

    # Return the validated username.
    return value

def validate_password(value):
    """Validate that a password contains at least 6 characters."""

    # Ensure that the password is a string.
    if not isinstance(value, str):
        raise ValidationError("Password must be text.")

    # Check the minimum password length.
    if len(value) < 6:
        raise ValidationError(
            "Password must contain at least 6 characters."
        )

    # Return the original password.
    return value