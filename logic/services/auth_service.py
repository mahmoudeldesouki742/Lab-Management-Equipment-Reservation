import hashlib
import hmac
import os

from data.repositories.user_repository import UserRepository
from logic.models import user
from logic.models.user import User
from logic.validators import (
    validate_required,
    validate_username,
    validate_password,
    validate_choice
)
from logic.exceptions import AuthenticationError, ValidationError
from data.database import Database
from Config import ROLES
from logic.exceptions import PermissionError

ITERATIONS = 100_000

class AuthService :
    """Handle user authentication and registration."""

    def __init__(self, db_path=None):
        """Initialize the authentication service with a database connection."""

        # Create a database instance.
        self.database = Database(db_path=db_path)

        # Initialize the user repository.
        self.user_repository = UserRepository(database=self.database)

    @staticmethod
    def hash_password(plain_password):
        """Hash a password using PBKDF2-HMAC with a random salt."""

        # Generate a random 16-byte salt.
        salt = os.urandom(16)

        # Derive the password hash using PBKDF2-HMAC.
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt,
            ITERATIONS
        )

        # Return the hash with its algorithm parameters and salt.
        return f"pbkdf2${ITERATIONS}${salt.hex()}${digest.hex()}"
    
    @staticmethod
    def verify_password(plain_password, stored_hash):
        """Verify a password against its stored PBKDF2 hash."""

        try:
            # Extract the algorithm, iterations, salt, and hash.
            algorithm, iterations, salt_hex, hash_hex = stored_hash.split("$")

            # Make sure the stored algorithm is supported.
            if algorithm != "pbkdf2":
                return False

            # Convert the stored values to their original types.
            iterations = int(iterations)
            salt = bytes.fromhex(salt_hex)

            # Hash the entered password using the stored salt.
            digest = hashlib.pbkdf2_hmac(
                "sha256",
                plain_password.encode("utf-8"),
                salt,
                iterations
            )

            # Compare the calculated hash with the stored hash.
            return hmac.compare_digest(digest.hex(), hash_hex)

        except (ValueError, TypeError, AttributeError, OverflowError):
            # Return False if the stored hash has an invalid format.
            return False


    def login(self, username, password):
        """Authenticate a user and return their User object."""

    # Validate and clean the username.
        username = validate_required(username, "Username")

    # Check that the password is not empty.
        if not isinstance(password, str) or not password.strip():
            raise ValidationError("Password is required.")

    # Find the user by username.
        user_data = self.user_repository.get_by_username(username)

    # Use the same error message for unknown users and wrong passwords.
        if user_data is None or not self.verify_password(
            password,
            user_data["password_hash"]
        ):
            raise AuthenticationError("Invalid username or password.")

    # Convert the database row into a User object.
        return User.from_dict(user_data)

    
    def register(self, user_data):
        """Register a new user and return their User object."""

        # Validate and clean the user information.
        username = validate_username(user_data.get("username"))
        password = validate_password(user_data.get("password"))
        full_name = validate_required(
            user_data.get("full_name"),
            "Full name"
        )
        role = validate_choice(user_data.get("role"), ROLES, "Role")

        # Check whether the username already exists.
        if self.user_repository.get_by_username(username) is not None:
            raise ValidationError("Username already exists.")

        # Hash the user's password.
        password_hash = self.hash_password(password)

        # Save the new user and get their generated ID.
        user_id = self.user_repository.add_user(
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            role=role
        )

        # Return the newly created User object.
        return User(
            user_id=user_id,
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            role=role
        )

    @staticmethod
    def require_admin(user):
        """Ensure that the user has Admin privileges."""

        # Check whether the user is an Admin.
        if user is None or not user.is_admin():
            raise PermissionError("Admin privileges are required.")