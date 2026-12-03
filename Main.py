
from types import SimpleNamespace

from UI.app import App


# مستخدم تجريبي
class DemoUser:

    def __init__(self):
        self.user_id = 1
        self.full_name = "Demo Admin"

    def is_admin(self):
        return True


# بيانات معدات تجريبية
class DemoEquipmentService:

    def get_all_equipment(self):
        return [
            SimpleNamespace(
                equipment_id=1,
                name="Microscope",
                status="Available"
            ),
            SimpleNamespace(
                equipment_id=2,
                name="Centrifuge",
                status="Under Maintenance"
            ),
            SimpleNamespace(
                equipment_id=3,
                name="Spectrometer",
                status="Available"
            ),
            SimpleNamespace(
                equipment_id=4,
                name="Old Computer",
                status="Retired"
            ),
        ]


# بيانات حجوزات تجريبية
class DemoReservationService:

    def get_all_reservations(self):
        return [
            SimpleNamespace(
                reservation_id=1,
                user_id=2,
                equipment_id=1,
                start_time="2026-12-04",
                end_time="2026-12-05",
                status="Pending"
            ),
            SimpleNamespace(
                reservation_id=2,
                user_id=3,
                equipment_id=3,
                start_time="2026-12-05",
                end_time="2026-12-06",
                status="Approved"
            ),
        ]


# بيانات صيانة تجريبية
class DemoMaintenanceService:

    def get_all_maintenance(self):
        return [
            SimpleNamespace(
                maintenance_id=1,
                equipment_id=2,
                description="Centrifuge needs repair",
                status="Open",
                reported_at="2026-12-02"
            )
        ]


def main():

    # إنشاء الخدمات التجريبية
    user = DemoUser()

    equipment_service = DemoEquipmentService()
    reservation_service = DemoReservationService()
    maintenance_service = DemoMaintenanceService()

    # تشغيل التطبيق بالكامل
    app = App(
        current_user=user,
        equipment_service=equipment_service,
        reservation_service=reservation_service,
        maintenance_service=maintenance_service
    )

    app.run()


if __name__ == "__main__":
    main()
