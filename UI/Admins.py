
from logic.services.auth_service import AuthService


ADMINS = [
    {
        "username": "mahmoud_eldesouki",
        "full_name": "Mahmoud EL Desouki",
        "password": "123456",
        "role": "Admin"
    },
    {
        "username": "marwan",
        "full_name": "Marwan Messllam",
        "password": "123456",
        "role": "Admin"
    },
    {
        "username": "sayed",
        "full_name": "Mahmoud Sayed",
        "password": "123456",
        "role": "Admin"
    },
    {
        "username": "nader",
        "full_name": "Mahmoud Nader",
        "password": "123456",
        "role": "Admin"
    },
    {
        "username": "alsadany",
        "full_name": "Marwan Alasdany",
        "password": "123456",
        "role": "Admin"
    }
]


def main():
    auth_service = AuthService()

    try:
        print("=" * 45)
        print("       LabShare - Admin Accounts")
        print("=" * 45)

        for admin in ADMINS:
            try:
                auth_service.register(admin)
                print(f"[SUCCESS] Admin created: {admin['username']}")

            except Exception as error:
                print(f"[FAILED] {admin['username']}: {error}")

        print("\nAdmin seeding finished.")

    finally:
        auth_service.database.close()


if __name__ == "__main__":
    main()


