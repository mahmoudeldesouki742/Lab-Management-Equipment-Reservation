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

from types import SimpleNamespace

from UI.app import App
from UI.login_view import LoginView

# الخدمات الحقيقية المربوطة بقاعدة البيانات
from logic.services.auth_service import AuthService
from logic.services.equipment_service import EquipmentService
from logic.services.reservation_service import ReservationService


# =========================================================
# بيانات صيانة تجريبية (لحد ما نربط الصيانة بالداتا بيز)
# =========================================================

class DemoMaintenanceService:
    """خدمة صيانة وهمية بترجع بيانات ثابتة عشان الـ Dashboard يشتغل."""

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
# Login
# =========================================================

def run_login(auth_service):
    """
    عرض شاشة الدخول.
    ترجع المستخدم لو نجح الدخول، أو None لو النافذة اتقفلت.
    """

    # نحفظ المستخدم هنا عشان نقدر نرجعه بعد ما النافذة تتقفل
    result = {"user": None}

    def on_success(user):
        """بتتنادى من شاشة الدخول بعد نجاح تسجيل الدخول."""

        result["user"] = user
        login.root.destroy()      # نقفل نافذة الدخول

    login = LoginView(auth_service, on_success)
    login.run()                   # بتفضل شغالة لحد ما النافذة تتقفل

    return result["user"]


# =========================================================
# تشغيل التطبيق
# =========================================================

def main():

    # إنشاء الخدمات مرة واحدة وتستخدم في كل الجلسات
    auth_service = AuthService()
    equipment_service = EquipmentService()
    reservation_service = ReservationService()
    maintenance_service = DemoMaintenanceService()

    # الحلقة دي بتخلي Sign out يرجّعنا لشاشة الدخول
    while True:

        # 1) شاشة الدخول
        user = run_login(auth_service)

        # المستخدم قفل نافذة الدخول من غير ما يسجل: نخرج من البرنامج
        if user is None:
            break

        # 2) فتح التطبيق بالمستخدم اللي سجل دخوله
        app = App(
            current_user=user,
            equipment_service=equipment_service,
            reservation_service=reservation_service,
            maintenance_service=maintenance_service
        )

        app.run()    # بتفضل شغالة لحد ما النافذة الرئيسية تتقفل

        # 3) لو مش Sign out يبقى قفل البرنامج بالـ X: نخرج
        #    (لو Sign out نكمل الحلقة ونرجع لشاشة الدخول)
        if not app.logged_out:
            break


# التشغيل بيبدأ من هنا لما تشغّل Main.py مباشرة
if __name__ == "__main__":
    main()