import os
import tempfile
import unittest

from logic.services.auth_service import AuthService
from logic.models.user import User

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

        # Verify the stored password hash.
        self.assertTrue(
            self.auth.verify_password(
            user_data["password"],
            saved_user["password_hash"]
        )
    )

