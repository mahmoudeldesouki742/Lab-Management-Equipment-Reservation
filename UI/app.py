
import tkinter as tk
from tkinter import messagebox

from UI.theme import (
    SIDEBAR_BG,
    ACTIVE_BG,
    TEXT_LIGHT,
    TEXT_MUTED,
    MAIN_BG,
    CARD_BG,
    USER_BOX_BG,
    FONT_NORMAL,
    FONT_MEDIUM,
    FONT_SUBTITLE,
)

from UI.dashboard_view import DashboardView
from UI.equipment_view import EquipmentView
from UI.reservation_view import ReservationsView
class App:
    """
    Main application window for LabShare.

    مسؤول عن:
    - إنشاء النافذة الرئيسية.
    - إنشاء Sidebar و Topbar.
    - التحكم في التنقل بين الصفحات.
    - عرض الصفحات المختلفة.
    - تطبيق صلاحيات Admin و Researcher.
    """

    def __init__(
        self,
        current_user,
        equipment_service,
        reservation_service,
        maintenance_service
    ):

        # =============================================
        # Main Window
        # =============================================

        self.root = tk.Tk()

        self.root.title("LabShare - Equipment Management System")
        self.root.geometry("1400x850")
        self.root.minsize(1100, 700)
        self.root.configure(bg=MAIN_BG)

        # =============================================
        # Dependencies
        # =============================================

        self.current_user = current_user

        self.equipment_service = equipment_service
        self.reservation_service = reservation_service
        self.maintenance_service = maintenance_service

        self.is_admin = self.current_user.is_admin()

        self.active_page = None
        self.nav_buttons = {}
        self.logged_out = False

        # =============================================
        # Build Application
        # =============================================

        self.build_layout()

        # عرض Dashboard عند تشغيل التطبيق
        self.show_dashboard()

        # التعامل مع إغلاق النافذة
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

    # =================================================
    # Main Layout
    # =================================================

    def build_layout(self):
        """إنشاء الهيكل الأساسي للتطبيق."""

        # الحاوية الرئيسية
        self.main_container = tk.Frame(
            self.root,
            bg=MAIN_BG
        )

        self.main_container.pack(
            fill="both",
            expand=True
        )

        # =============================================
        # Sidebar
        # =============================================

        self.sidebar = tk.Frame(
            self.main_container,
            bg=SIDEBAR_BG,
            width=240
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # إنشاء القائمة الجانبية
        self.build_sidebar()

        # =============================================
        # Main Content
        # =============================================

        self.content_container = tk.Frame(
            self.main_container,
            bg=MAIN_BG
        )

        self.content_container.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Topbar
        self.build_topbar()

        # Page Container
        self.page_container = tk.Frame(
            self.content_container,
            bg=MAIN_BG
        )

        self.page_container.pack(
            fill="both",
            expand=True
        )

    # =================================================
    # Sidebar
    # =================================================

    def build_sidebar(self):
        """إنشاء القائمة الجانبية."""

        # ---------------------------------------------
        # Project Logo
        # ---------------------------------------------

        logo_frame = tk.Frame(
            self.sidebar,
            bg=SIDEBAR_BG
        )

        logo_frame.pack(
            fill="x",
            padx=20,
            pady=(25, 35)
        )

        tk.Label(
            logo_frame,
            text="LabShare",
            bg=SIDEBAR_BG,
            fg=TEXT_LIGHT,
            font=("Arial", 21, "bold")
        ).pack(anchor="w")

        tk.Label(
            logo_frame,
            text="Equipment Management",
            bg=SIDEBAR_BG,
            fg=TEXT_MUTED,
            font=("Arial", 9)
        ).pack(
            anchor="w",
            pady=(5, 0)
        )

        # ---------------------------------------------
        # Navigation Menu
        # ---------------------------------------------

        nav_frame = tk.Frame(
            self.sidebar,
            bg=SIDEBAR_BG
        )

        nav_frame.pack(
            fill="x",
            padx=12
        )

        tk.Label(
            nav_frame,
            text="MAIN MENU",
            bg=SIDEBAR_BG,
            fg=TEXT_MUTED,
            font=("Arial", 9, "bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 10)
        )

        # Dashboard
        self.add_nav_button(
            nav_frame,
            "Dashboard",
            self.show_dashboard,
            "dashboard"
        )

        # Equipment
        self.add_nav_button(
            nav_frame,
            "Equipment",
            lambda: self.navigate_to("equipment"),
            "equipment"
        )

        # Admin Pages
        if self.is_admin:

            self.add_nav_button(
                nav_frame,
                "Reservations",
                lambda: self.navigate_to("reservations"),
                "reservations"
            )

            self.add_nav_button(
                nav_frame,
                "Maintenance",
                lambda: self.navigate_to("maintenance"),
                "maintenance"
            )

            self.add_nav_button(
                nav_frame,
                "Reports",
                lambda: self.navigate_to("reports"),
                "reports"
            )

        # Researcher Pages
        else:

            self.add_nav_button(
                nav_frame,
                "My Reservations",
                lambda: self.navigate_to("reservations"),
                "reservations"
            )

        # ---------------------------------------------
        # User Information
        # ---------------------------------------------

        user_frame = tk.Frame(
            self.sidebar,
            bg=USER_BOX_BG
        )

        user_frame.pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=15
        )

        user_name = getattr(
            self.current_user,
            "full_name",
            "User"
        )

        user_role = (
            "Administrator"
            if self.is_admin
            else "Researcher"
        )

        tk.Label(
            user_frame,
            text=user_name,
            bg=USER_BOX_BG,
            fg=TEXT_LIGHT,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=(12, 3)
        )

        tk.Label(
            user_frame,
            text=user_role,
            bg=USER_BOX_BG,
            fg=TEXT_MUTED,
            font=("Arial", 9)
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 12)
        )

    # =================================================
    # Navigation Buttons
    # =================================================

    def add_nav_button(self, parent, text, command, page_name):
        """إنشاء زر تنقل وإضافته إلى القائمة."""

        button = tk.Button(
            parent,
            text=f"   {text}",
            command=command,
            bg=SIDEBAR_BG,
            fg=TEXT_MUTED,
            activebackground=ACTIVE_BG,
            activeforeground=TEXT_LIGHT,
            font=FONT_NORMAL,
            relief="flat",
            bd=0,
            cursor="hand2",
            anchor="w",
            padx=12,
            pady=12
        )

        button.pack(
            fill="x",
            pady=2
        )

        self.nav_buttons[page_name] = button

    def set_active_nav(self, page_name):
        """تغيير شكل زر الصفحة النشطة."""

        for name, button in self.nav_buttons.items():

            if name == page_name:

                button.configure(
                    bg=ACTIVE_BG,
                    fg=TEXT_LIGHT
                )

            else:

                button.configure(
                    bg=SIDEBAR_BG,
                    fg=TEXT_MUTED
                )

    # =================================================
    # Topbar
    # =================================================

    def build_topbar(self):
        """إنشاء الشريط العلوي."""

        self.topbar = tk.Frame(
            self.content_container,
            bg=CARD_BG,
            height=65
        )

        self.topbar.pack(
            fill="x"
        )

        self.topbar.pack_propagate(False)

        # Application Title
        tk.Label(
            self.topbar,
            text="Laboratory Management System",
            bg=CARD_BG,
            fg="#111c2e",
            font=FONT_MEDIUM
        ).pack(
            side="left",
            padx=25
        )

        # Current User
        user_name = getattr(
            self.current_user,
            "full_name",
            "User"
        )

        tk.Label(
            self.topbar,
            text=user_name,
            bg=CARD_BG,
            fg="#111c2e",
            font=FONT_NORMAL
        ).pack(
            side="right",
            padx=25
        )

    # =================================================
    # Page Management
    # =================================================

    def clear_page(self):
        """حذف محتويات الصفحة الحالية."""

        for widget in self.page_container.winfo_children():
            widget.destroy()

    # =================================================
    # Dashboard
    # =================================================

    def show_dashboard(self):
        """عرض Dashboard."""

        self.clear_page()

        self.active_page = "dashboard"

        self.set_active_nav("dashboard")

        DashboardView(
            parent=self.page_container,
            current_user=self.current_user,
            equipment_service=self.equipment_service,
            reservation_service=self.reservation_service,
            maintenance_service=self.maintenance_service,
            on_navigate=self.navigate_to
        )

    # =================================================
    # Navigation
    # =================================================

    def navigate_to(self, page_name):
        """التحكم في التنقل بين صفحات التطبيق."""

        # العودة إلى Dashboard
        if page_name == "dashboard":
            self.show_dashboard()
            return

        # الصفحات المتاحة
        allowed_pages = {
            "equipment",
            "reservations",
            "maintenance",
            "reports"
        }

        if page_name not in allowed_pages:
            return

        # التحقق من الصلاحيات
        if not self.is_admin and page_name in {
            "maintenance",
            "reports"
        }:

            messagebox.showwarning(
                "Access Denied",
                "You do not have permission to access this page."
            )

            return

        # حذف الصفحة القديمة
        self.clear_page()

        self.active_page = page_name

        self.set_active_nav(page_name)

        # ---------------------------------------------
        # Equipment Page
        # ---------------------------------------------

        if page_name == "equipment":

            EquipmentView(
                parent=self.page_container,
                current_user=self.current_user,
                equipment_service=self.equipment_service
            )

            return
                # ---------------------------------------------
        # Reservations Page
        # ---------------------------------------------

        if page_name == "reservations":

            ReservationsView(
                parent=self.page_container,
                current_user=self.current_user,
                reservation_service=self.reservation_service,
                equipment_service=self.equipment_service
            )

            return

        # ---------------------------------------------
        # Other Pages (Temporary Placeholders)
        # ---------------------------------------------

        page_titles = {
            "reservations": (
                "Reservations"
                if self.is_admin
                else "My Reservations"
            ),
            "maintenance": "Maintenance",
            "reports": "Reports"
        }

        tk.Label(
            self.page_container,
            text=page_titles[page_name],
            bg=MAIN_BG,
            fg="#111c2e",
            font=FONT_SUBTITLE
        ).pack(
            anchor="w",
            padx=25,
            pady=25
        )

        tk.Label(
            self.page_container,
            text="This page is not connected yet.",
            bg=MAIN_BG,
            fg=TEXT_MUTED,
            font=FONT_NORMAL
        ).pack(
            anchor="w",
            padx=25
        )

    # =================================================
    # Application Control
    # =================================================

    def on_close(self):
        """إغلاق النافذة الرئيسية."""

        self.root.destroy()
      
    def logout(self):
        """تسجيل الخروج والعودة لشاشة الدخول."""

        if messagebox.askyesno(
            "Sign out",
            "Are you sure you want to sign out?"
        ):
            self.logged_out = True
            self.root.destroy()
    def run(self):
        """بدء تشغيل التطبيق."""

        self.root.mainloop()
