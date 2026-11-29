import os
import tempfile
import unittest

from logic.services.auth_service import AuthService
from logic.models.user import User
from logic.exceptions import AuthenticationError
from logic.exceptions import ValidationError

class TestAuthService(unittest.TestCase):
    """Test authentication and registration services."""

    def setUp(self):
        """Create a temporary database before each test."""

        # Create a temporary directory.
        self.temp_dir = tempfile.TemporaryDirectory()

        # Define the temporary database path.
        db_path = os.path.join(
            self.temp_dir.name,
            "test_labshare.db"
        )

        # Initialize the authentication service.
        self.auth = AuthService(db_path=db_path)

        # Create the database tables.
        self.auth.database.init_schema()

    def tearDown(self):
        """Close the database and remove temporary files."""

        # Close the database connection.
        self.auth.database.close()

        # Remove the temporary directory.
        self.temp_dir.cleanup()

    def test_register_success(self):
        """Test successful registration of a new user."""

        # Prepare valid user data.
        user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Register the new user.
        registered_user = self.auth.register(user_data)

        # Check the returned object.
        self.assertIsInstance(registered_user, User)

        # Check the user's information.
        self.assertEqual(registered_user.username, "ahmed_123")
        self.assertEqual(registered_user.full_name, "Ahmed Ali")
        self.assertEqual(registered_user.role, "Researcher")

        # Make sure the password is hashed.
        self.assertNotEqual(
            registered_user.password_hash,
            user_data["password"]
        )

        # Retrieve the user from the database.
        saved_user = self.auth.user_repository.get_by_username(
            "ahmed_123"
        )

        # Check that the user was saved correctly.
        self.assertIsNotNone(saved_user)
        self.assertIsNotNone(registered_user.created_at)

        # Verify the stored password hash.
        self.assertTrue(
            self.auth.verify_password(
            user_data["password"],
            saved_user["password_hash"]
        )
    )

    def test_login_success(self):
        """Test successful login with valid credentials."""

        # Prepare valid user data.
        user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Register the user first.
        self.auth.register(user_data)

        # Log in using the registered credentials.
        logged_in_user = self.auth.login(
            "ahmed_123",
            "Secure123"
        )

        # Check the returned object.
        self.assertIsInstance(logged_in_user, User)

        # Check the logged-in user's information.
        self.assertEqual(logged_in_user.username, "ahmed_123")
        self.assertEqual(logged_in_user.full_name, "Ahmed Ali")
        self.assertEqual(logged_in_user.role, "Researcher")

    def test_login_wrong_password(self):
        """Test login failure when the password is incorrect."""

        # Prepare valid user data.
        user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Register the user first.
        self.auth.register(user_data)

        # Check that login raises AuthenticationError.
        with self.assertRaises(AuthenticationError) as context:
            self.auth.login("ahmed_123", "Wrong123")

        self.assertEqual(
            str(context.exception),
            "Invalid username or password.")

    def test_login_non_existing_user(self):
        """Test login failure when the username does not exist."""

        # Attempt to log in with a non-existing username.
        with self.assertRaises(AuthenticationError) as context:
            self.auth.login("unknown_user", "Secure123")

        # Check the authentication error message.
        self.assertEqual(
            str(context.exception),
            "Invalid username or password."
        )            

    def test_register_duplicate_username(self):
        """Test registration failure when the username already exists."""

        # Prepare user data.
        user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Register the user for the first time.
        self.auth.register(user_data)

        # Check that registering the same username raises an error.
        with self.assertRaises(ValidationError):
            self.auth.register(user_data)

    def test_login_empty_username(self):
        """Test login failure when the username is empty."""

        # Check that an empty username raises ValidationError.
        with self.assertRaises(ValidationError):
            self.auth.login("   ", "Secure123")

    def test_login_empty_password(self):
        """Test login failure when the password is empty."""

        # Check that an empty password raises ValidationError.
        with self.assertRaises(ValidationError):
            self.auth.login("ahmed_123", "")

        # Check that a whitespace-only password is also rejected.
        with self.assertRaises(ValidationError):
            self.auth.login("ahmed_123", "   ")

    def test_register_invalid_role(self):
        """Test registration failure when the role is invalid."""

        # Prepare user data with an invalid role.
        user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Guest"
        }

        # Check that an invalid role raises ValidationError.
        with self.assertRaises(ValidationError):
            self.auth.register(user_data)           

    def test_register_short_password(self):
        """Test registration failure when the password is too short."""

        # Prepare user data with a short password.
        user_data = {
            "username": "ahmed_123",
            "password": "abc12",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Check that a short password raises ValidationError.
        with self.assertRaises(ValidationError):
            self.auth.register(user_data)             

    def test_same_password_different_hashes(self):
        """Test that identical passwords produce different hashes."""

        # Prepare data for the first user.
        first_user_data = {
            "username": "ahmed_123",
            "password": "Secure123",
            "full_name": "Ahmed Ali",
            "role": "Researcher"
        }

        # Prepare data for the second user.
        second_user_data = {
            "username": "mohamed_123",
            "password": "Secure123",
            "full_name": "Mohamed Ali",
            "role": "Researcher"
        }

        # Register both users.
        first_user = self.auth.register(first_user_data)
        second_user = self.auth.register(second_user_data)

        # Check that their password hashes are different.
        self.assertNotEqual(
            first_user.password_hash,
            second_user.password_hash
        )            

    def test_verify_password_malformed_hash(self):
        """Test that a malformed password hash returns False."""

        # Verify a password against an invalid stored hash.
        result = self.auth.verify_password(
            "Secure123",
            "invalid_hash"
        )

        # Make sure verification returns False.
        self.assertFalse(result)