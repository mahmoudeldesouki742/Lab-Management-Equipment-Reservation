
from types import SimpleNamespace

from UI.app import App
from logic.services.equipment_service import EquipmentService


# =========================================================
# مستخدم تجريبي
# =========================================================

class DemoUser:

    def __init__(self):
        self.user_id = 1
        self.full_name = "Mahmoud EL Desouki"

    def is_admin(self):
        return True


# =========================================================
# بيانات حجوزات تجريبية
# =========================================================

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


# =========================================================
# بيانات صيانة تجريبية
# =========================================================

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


# =========================================================
# تشغيل التطبيق
# =========================================================

def main():

    # إنشاء المستخدم التجريبي
    user = DemoUser()

    # إنشاء EquipmentService الحقيقي
    # سيستخدم قاعدة البيانات والتصنيفات الفعلية
    equipment_service = EquipmentService()

    # إنشاء الخدمات التجريبية الأخرى
    reservation_service = DemoReservationService()
    maintenance_service = DemoMaintenanceService()

    # إنشاء التطبيق
    app = App(
        current_user=user,
        equipment_service=equipment_service,
        reservation_service=reservation_service,
        maintenance_service=maintenance_service
    )

    # تشغيل التطبيق
    app.run()


if __name__ == "__main__":
    main()
