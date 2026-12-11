
"""
Main
----
نقطة تشغيل برنامج LabShare.

ترتيب العمل:
1. تظهر شاشة تسجيل الدخول.
2. بعد الدخول الناجح تُغلق وتُفتح النافذة الرئيسية (App).
3. لو المستخدم ضغط Sign out نرجع لشاشة الدخول من جديد.
4. لو قفل النافذة الرئيسية بالـ X يتقفل البرنامج.
"""

from UI.app import App
from UI.login_view import LoginView

# الخدمات الحقيقية المربوطة بقاعدة البيانات
from logic.services.auth_service import AuthService
from logic.services.equipment_service import EquipmentService
from logic.services.reservation_service import ReservationService
from logic.services.maintenance_service import MaintenanceService


# =========================================================
# Login
# =========================================================

def run_login(auth_service):
    """
    عرض شاشة الدخول.
    ترجع المستخدم لو نجح الدخول، أو None لو النافذة اتقفلت.
    """

    result = {"user": None}

    def on_success(user):
        result["user"] = user
        login.root.destroy()

    login = LoginView(auth_service, on_success)
    login.run()

    return result["user"]


# =========================================================
# تشغيل التطبيق
# =========================================================

def main():

    # إنشاء الخدمات الحقيقية مرة واحدة
    auth_service = AuthService()
    equipment_service = EquipmentService()
    reservation_service = ReservationService()
    maintenance_service = MaintenanceService()

    # الحلقة دي بتخلي Sign out يرجّعنا لشاشة الدخول
    while True:

        # 1) شاشة الدخول
        user = run_login(auth_service)

        # المستخدم قفل نافذة الدخول من غير تسجيل
        if user is None:
            break

        # 2) فتح التطبيق بالمستخدم اللي سجل دخوله
        app = App(
            current_user=user,
            equipment_service=equipment_service,
            reservation_service=reservation_service,
            maintenance_service=maintenance_service
        )

        app.run()

        # 3) لو قفل النافذة بالـ X نخرج من البرنامج
        if not app.logged_out:
            break


# =========================================================
# نقطة تشغيل البرنامج
# =========================================================

if __name__ == "__main__":
    main()


