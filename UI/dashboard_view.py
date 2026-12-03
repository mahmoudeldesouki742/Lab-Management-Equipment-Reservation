
import tkinter as tk
from tkinter import ttk, messagebox

from UI.theme import (
    SIDEBAR_BG,
    ACTIVE_BG,
    TEXT_MUTED,
    MAIN_BG,
    CARD_BG,
)

from UI.components import (
    create_card,
    create_page_header,
    create_data_table,
    apply_status_badges,
    create_primary_button,
    create_secondary_button,
)


class DashboardView:
    """
    Dashboard الرئيسية لنظام LabShare.

    تعرض واجهة مختلفة حسب دور المستخدم:
    - Admin Dashboard
    - Researcher Dashboard
    """

    def __init__(
        self,
        parent,
        current_user,
        equipment_service,
        reservation_service,
        maintenance_service,
        on_navigate=None
    ):

        self.parent = parent
        self.current_user = current_user

        self.equipment_service = equipment_service
        self.reservation_service = reservation_service
        self.maintenance_service = maintenance_service

        self.on_navigate = on_navigate

        self.bg = MAIN_BG
        self.card_bg = CARD_BG
        self.text_color = SIDEBAR_BG
        self.muted = TEXT_MUTED

        # تحديد دور المستخدم
        self.is_admin = self.current_user.is_admin()

        # إنشاء الحاوية الرئيسية
        self.main_frame = tk.Frame(
            self.parent,
            bg=self.bg
        )

        self.main_frame.pack(
            fill="both",
            expand=True
        )

        # بناء الواجهة المناسبة
        if self.is_admin:
            self.build_admin_dashboard()
        else:
            self.build_researcher_dashboard()

    # =====================================================
    # General Helpers
    # =====================================================

    def clear_frame(self):
        """مسح محتويات الصفحة."""

        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def create_scrollable_area(self):
        """إنشاء منطقة قابلة للتمرير."""

        container = tk.Frame(
            self.main_frame,
            bg=self.bg
        )

        container.pack(
            fill="both",
            expand=True
        )

        canvas = tk.Canvas(
            container,
            bg=self.bg,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        content = tk.Frame(
            canvas,
            bg=self.bg
        )

        content.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        window_id = canvas.create_window(
            (0, 0),
            window=content,
            anchor="nw"
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window_id,
                width=event.width
            )
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        return content

    def create_stat_card(
        self,
        parent,
        title,
        value,
        description,
        accent_color=ACTIVE_BG
    ):
        """إنشاء كارت إحصائية قابل لإعادة الاستخدام."""

        card = create_card(
            parent,
            padding=18,
            background=self.card_bg
        )

        card.configure(
            highlightthickness=1,
            highlightbackground="#e5e7eb"
        )

        tk.Label(
            card,
            text=title,
            bg=self.card_bg,
            fg=self.muted,
            font=("Arial", 10)
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(value),
            bg=self.card_bg,
            fg=self.text_color,
            font=("Arial", 25, "bold")
        ).pack(
            anchor="w",
            pady=(10, 5)
        )

        tk.Label(
            card,
            text=description,
            bg=self.card_bg,
            fg=self.muted,
            font=("Arial", 9)
        ).pack(anchor="w")

        tk.Frame(
            card,
            bg=accent_color,
            height=4
        ).pack(
            fill="x",
            side="bottom",
            pady=(12, 0)
        )

        return card

    def create_section_title(self, parent, title):
        """إنشاء عنوان لقسم داخل الصفحة."""

        tk.Label(
            parent,
            text=title,
            bg=self.bg,
            fg=self.text_color,
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            pady=(18, 10)
        )

    def show_error(self, error):
        """عرض رسالة الخطأ للمستخدم."""

        messagebox.showerror(
            "LabShare",
            str(error),
            parent=self.main_frame
        )

    def navigate(self, page):
        """طلب الانتقال إلى صفحة أخرى من App."""

        if self.on_navigate:
            self.on_navigate(page)

    def get_equipment_data(self):
        """جلب جميع المعدات."""

        return self.equipment_service.get_all_equipment()

    def get_maintenance_data(self):
        """جلب جميع سجلات الصيانة."""

        return self.maintenance_service.get_all_maintenance()

    def add_reservation_badges(self, tree):
        """إضافة Badges إلى عمود حالة الحجوزات."""

        apply_status_badges(
            tree,
            status_column="status"
        )

    def add_maintenance_badges(self, tree):
        """إضافة Badges إلى عمود حالة الصيانة."""

        apply_status_badges(
            tree,
            status_column="status"
        )

    # =====================================================
    # Admin Dashboard
    # =====================================================

    def build_admin_dashboard(self):
        """إنشاء Dashboard خاصة بالـ Admin."""

        self.clear_frame()

        content = self.create_scrollable_area()

        # ---------------- Header ----------------

        header = create_page_header(
            content,
            "Admin Dashboard",
            "Overview of laboratory equipment, reservations and maintenance."
        )

        header.pack(
            fill="x",
            padx=24,
            pady=(20, 10)
        )

        # ---------------- Load Data ----------------

        try:
            equipment = self.get_equipment_data()
            maintenance = self.get_maintenance_data()

            reservations = (
                self.reservation_service.get_all_reservations()
            )

        except Exception as error:
            self.show_error(error)
            return

        # ---------------- Equipment Statistics ----------------

        total_equipment = len(equipment)

        available = sum(
            1 for item in equipment
            if item.status == "Available"
        )

        under_maintenance = sum(
            1 for item in equipment
            if item.status == "Under Maintenance"
        )

        retired = sum(
            1 for item in equipment
            if item.status == "Retired"
        )

        pending_reservations = sum(
            1 for item in reservations
            if item.status == "Pending"
        )

        # ---------------- Statistics Cards ----------------

        cards_frame = tk.Frame(
            content,
            bg=self.bg
        )

        cards_frame.pack(
            fill="x",
            padx=24,
            pady=10
        )

        stats = [
            (
                "Total Equipment",
                total_equipment,
                "Registered equipment",
                ACTIVE_BG
            ),
            (
                "Available Equipment",
                available,
                "Ready for reservation",
                "#14B8A6"
            ),
            (
                "Under Maintenance",
                under_maintenance,
                "Currently being maintained",
                "#E59B32"
            ),
            (
                "Retired Equipment",
                retired,
                "Retired equipment",
                "#DC5B5B"
            ),
            (
                "Pending Reservations",
                pending_reservations,
                "Waiting for approval",
                "#8B6CE8"
            ),
        ]

        for index, (title, value, description, color) in enumerate(stats):

            card = self.create_stat_card(
                cards_frame,
                title,
                value,
                description,
                color
            )

            card.grid(
                row=0,
                column=index,
                padx=6,
                sticky="nsew"
            )

            cards_frame.grid_columnconfigure(
                index,
                weight=1
            )

        # ---------------- Recent Reservations ----------------

        self.create_section_title(
            content,
            "Recent Reservations"
        )

        reservation_card = create_card(
            content,
            padding=12
        )

        reservation_card.pack(
            fill="x",
            padx=24
        )

        columns = (
            "reservation_id",
            "user_id",
            "equipment_id",
            "start_time",
            "end_time",
            "status"
        )

        headings = (
            "Reservation ID",
            "Researcher ID",
            "Equipment ID",
            "Start Time",
            "End Time",
            "Status"
        )

        table_frame, tree = create_data_table(
            reservation_card,
            columns,
            headings=headings,
            height=7
        )

        table_frame.pack(
            fill="x",
            expand=True
        )

        recent_reservations = sorted(
            reservations,
            key=lambda item: item.reservation_id,
            reverse=True
        )[:7]

        for reservation in recent_reservations:

            tree.insert(
                "",
                "end",
                values=(
                    reservation.reservation_id,
                    reservation.user_id,
                    reservation.equipment_id,
                    reservation.start_time,
                    reservation.end_time,
                    reservation.status
                )
            )

        # إضافة Badges بعد إدخال الصفوف
        self.add_reservation_badges(tree)

        # ---------------- Maintenance Overview ----------------

        self.create_section_title(
            content,
            "Maintenance Overview"
        )

        maintenance_card = create_card(
            content,
            padding=12
        )

        maintenance_card.pack(
            fill="x",
            padx=24,
            pady=(0, 20)
        )

        maintenance_columns = (
            "maintenance_id",
            "equipment_id",
            "description",
            "status",
            "reported_at"
        )

        maintenance_headings = (
            "Maintenance ID",
            "Equipment ID",
            "Description",
            "Status",
            "Reported At"
        )

        maintenance_frame, maintenance_tree = create_data_table(
            maintenance_card,
            maintenance_columns,
            headings=maintenance_headings,
            height=5
        )

        maintenance_frame.pack(
            fill="x",
            expand=True
        )

        for item in maintenance[:5]:

            maintenance_tree.insert(
                "",
                "end",
                values=(
                    item.maintenance_id,
                    item.equipment_id,
                    item.description,
                    item.status,
                    item.reported_at
                )
            )

        # إضافة Badges لحالات الصيانة
        self.add_maintenance_badges(maintenance_tree)

        # ---------------- Quick Navigation ----------------

        actions_frame = tk.Frame(
            content,
            bg=self.bg
        )

        actions_frame.pack(
            fill="x",
            padx=24,
            pady=(0, 25)
        )

        create_primary_button(
            actions_frame,
            "Manage Equipment",
            lambda: self.navigate("equipment")
        ).pack(
            side="left",
            padx=5
        )

        create_secondary_button(
            actions_frame,
            "View Reservations",
            lambda: self.navigate("reservations")
        ).pack(
            side="left",
            padx=5
        )

        create_secondary_button(
            actions_frame,
            "View Maintenance",
            lambda: self.navigate("maintenance")
        ).pack(
            side="left",
            padx=5
        )

    # =====================================================
    # Researcher Dashboard
    # =====================================================

    def build_researcher_dashboard(self):
        """إنشاء Dashboard خاصة بالباحث."""

        self.clear_frame()

        content = self.create_scrollable_area()

        # ---------------- Header ----------------

        header = create_page_header(
            content,
            "My Dashboard",
            f"Welcome, {self.current_user.full_name}. "
            "Manage your laboratory reservations."
        )

        header.pack(
            fill="x",
            padx=24,
            pady=(20, 10)
        )

        # ---------------- Load Data ----------------

        try:
            equipment = self.get_equipment_data()

            reservations = (
                self.reservation_service.get_user_reservations(
                    self.current_user.user_id
                )
            )

        except Exception as error:
            self.show_error(error)
            return

        # ---------------- Reservation Statistics ----------------

        total_reservations = len(reservations)

        pending = sum(
            1 for item in reservations
            if item.status == "Pending"
        )

        approved = sum(
            1 for item in reservations
            if item.status == "Approved"
        )

        completed = sum(
            1 for item in reservations
            if item.status == "Completed"
        )

        available_equipment = sum(
            1 for item in equipment
            if item.status == "Available"
        )

        # ---------------- Statistics Cards ----------------

        cards_frame = tk.Frame(
            content,
            bg=self.bg
        )

        cards_frame.pack(
            fill="x",
            padx=24,
            pady=10
        )

        stats = [
            (
                "My Reservations",
                total_reservations,
                "All your reservations",
                ACTIVE_BG
            ),
            (
                "Pending",
                pending,
                "Waiting for approval",
                "#E59B32"
            ),
            (
                "Approved",
                approved,
                "Approved reservations",
                "#14B8A6"
            ),
            (
                "Completed",
                completed,
                "Completed reservations",
                "#8B6CE8"
            ),
            (
                "Available Equipment",
                available_equipment,
                "Available equipment items",
                ACTIVE_BG
            ),
        ]

        for index, (title, value, description, color) in enumerate(stats):

            card = self.create_stat_card(
                cards_frame,
                title,
                value,
                description,
                color
            )

            card.grid(
                row=0,
                column=index,
                padx=6,
                sticky="nsew"
            )

            cards_frame.grid_columnconfigure(
                index,
                weight=1
            )

        # ---------------- My Recent Reservations ----------------

        self.create_section_title(
            content,
            "My Recent Reservations"
        )

        reservation_card = create_card(
            content,
            padding=12
        )

        reservation_card.pack(
            fill="x",
            padx=24
        )

        columns = (
            "reservation_id",
            "equipment_id",
            "start_time",
            "end_time",
            "status"
        )

        headings = (
            "Reservation ID",
            "Equipment ID",
            "Start Time",
            "End Time",
            "Status"
        )

        table_frame, tree = create_data_table(
            reservation_card,
            columns,
            headings=headings,
            height=7
        )

        table_frame.pack(
            fill="x",
            expand=True
        )

        recent_reservations = sorted(
            reservations,
            key=lambda item: item.reservation_id,
            reverse=True
        )[:7]

        for reservation in recent_reservations:

            tree.insert(
                "",
                "end",
                values=(
                    reservation.reservation_id,
                    reservation.equipment_id,
                    reservation.start_time,
                    reservation.end_time,
                    reservation.status
                )
            )

        # إضافة Badges لحالات الحجوزات
        self.add_reservation_badges(tree)

        # ---------------- Available Equipment ----------------

        self.create_section_title(
            content,
            "Available Equipment"
        )

        equipment_card = create_card(
            content,
            padding=12
        )

        equipment_card.pack(
            fill="x",
            padx=24
        )

        equipment_columns = (
            "equipment_id",
            "name",
            "status"
        )

        equipment_headings = (
            "Equipment ID",
            "Equipment Name",
            "Status"
        )

        equipment_frame, equipment_tree = create_data_table(
            equipment_card,
            equipment_columns,
            headings=equipment_headings,
            height=5
        )

        equipment_frame.pack(
            fill="x",
            expand=True
        )

        available_items = [
            item for item in equipment
            if item.status == "Available"
        ][:5]

        for item in available_items:

            equipment_tree.insert(
                "",
                "end",
                values=(
                    item.equipment_id,
                    item.name,
                    item.status
                )
            )

        # إضافة Badges لحالات المعدات
        apply_status_badges(
            equipment_tree,
            status_column="status"
        )

        # ---------------- Quick Navigation ----------------

        actions_frame = tk.Frame(
            content,
            bg=self.bg
        )

        actions_frame.pack(
            fill="x",
            padx=24,
            pady=20
        )

        create_primary_button(
            actions_frame,
            "Browse Equipment",
            lambda: self.navigate("equipment")
        ).pack(
            side="left",
            padx=5
        )

        create_secondary_button(
            actions_frame,
            "My Reservations",
            lambda: self.navigate("reservations")
        ).pack(
            side="left",
            padx=5
        )
