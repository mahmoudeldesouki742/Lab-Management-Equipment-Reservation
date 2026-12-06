import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv

from datetime import datetime, timedelta

from Config import DATETIME_FORMAT

from UI.theme import (
    MAIN_BG,
    CARD_BG,
    TEXT_MUTED,
    FONT_NORMAL,
    FONT_MEDIUM,
    FONT_SUBTITLE,
    FONT_TITLE
)


class ReportsView:

    def __init__(
        self,
        parent,
        equipment_service,
        reservation_service,
        maintenance_service
    ):
        self.equipment_service = equipment_service
        self.reservation_service = reservation_service
        self.maintenance_service = maintenance_service

        self.parent = parent
        self.date_range = "Last 30 Days"

        self.report_data = {}
        self.utilization_data = []
        self.activity_data = []

        self.parent.configure(bg=MAIN_BG)

        self.build_page()
        self.refresh_report()

    # ==========================================
    # Helper Functions
    # ==========================================

    def get_value(self, item, key, default=None):
        if isinstance(item, dict):
            return item.get(key, default)

        return getattr(item, key, default)

    def parse_datetime(self, value):
        if isinstance(value, datetime):
            return value

        if not value:
            return None

        formats = [
            DATETIME_FORMAT,
            "%Y-%m-%d",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S"
        ]

        for date_format in formats:
            try:
                return datetime.strptime(
                    str(value),
                    date_format
                )
            except (ValueError, TypeError):
                continue

        return None

    def get_period_start(self):
        if self.date_range == "Last 30 Days":
            return datetime.now() - timedelta(days=30)

        if self.date_range == "Last 90 Days":
            return datetime.now() - timedelta(days=90)

        return None

    def is_in_period(self, date_value):
        """
        التاريخ لازم يكون بين بداية الفترة ودلوقتي.
        مناسبة للسجلات اللي تاريخها دايمًا في الماضي (زي تاريخ الإبلاغ عن الصيانة).
        """

        period_start = self.get_period_start()

        if period_start is None:
            return True

        record_date = self.parse_datetime(date_value)

        if record_date is None:
            return False

        return period_start <= record_date <= datetime.now()

    def is_since_period_start(self, date_value):
        """
        التاريخ لازم يكون بعد بداية الفترة، من غير حد أقصى.
        مناسبة للحجوزات، لأن الحجز بيبدأ في المستقبل (Pending / Approved)
        ولازم يظهر في التقرير.
        """

        period_start = self.get_period_start()

        if period_start is None:
            return True

        record_date = self.parse_datetime(date_value)

        if record_date is None:
            return False

        return record_date >= period_start

    def get_status_count(self, records, status):
        target_status = status.strip().lower()

        return sum(
            1
            for record in records
            if str(
                self.get_value(record, "status", "")
            ).strip().lower() == target_status
        )

    def get_status_color(self, status):
        colors = {
            "completed": "#10b981",
            "approved": "#3b6cf6",
            "pending": "#f59e0b",
            "rejected": "#ef4444",
            "cancelled": "#8a96a8",
            "in progress": "#f59e0b",
            "open": "#ef4444",
            "closed": "#10b981"
        }

        return colors.get(status.strip().lower(), "#8a96a8")

    def create_colored_bar(self, parent, percentage, color):
        bar = tk.Canvas(
            parent,
            height=10,
            bg="#edf0f4",
            highlightthickness=0,
            bd=0
        )

        def draw_bar(event=None):
            bar.delete("progress")

            width = bar.winfo_width()

            if width <= 1:
                return

            filled_width = (
                width * max(0, min(percentage, 100)) / 100
            )

            if filled_width > 0:
                bar.create_rectangle(
                    0,
                    0,
                    filled_width,
                    10,
                    fill=color,
                    outline="",
                    tags="progress"
                )

        bar.bind("<Configure>", draw_bar)
        bar.pack(fill="x", pady=(6, 0))
        bar.after_idle(draw_bar)

        return bar

    # ==========================================
    # Page Layout
    # ==========================================

    def build_page(self):
        self.main_frame = tk.Frame(
            self.parent,
            bg=MAIN_BG
        )

        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=20
        )

        self.build_header()

        self.cards_frame = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.cards_frame.pack(
            fill="x",
            pady=(18, 16)
        )

        self.first_row = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.first_row.pack(
            fill="both",
            expand=True,
            pady=(0, 16)
        )

        self.second_row = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.second_row.pack(
            fill="both",
            expand=True,
            pady=(0, 16)
        )

        self.activity_frame = self.create_section(
            self.main_frame,
            "Recent Activity",
            "Latest system activity"
        )

        self.activity_frame.pack(
            fill="both",
            expand=True
        )

        self.build_reservations_section()
        self.build_top_equipment_section()
        self.build_utilization_section()
        self.build_maintenance_section()
        self.build_activity_section()

    def build_header(self):
        header = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        header.pack(fill="x")

        title_frame = tk.Frame(
            header,
            bg=MAIN_BG
        )

        title_frame.pack(side="left")

        tk.Label(
            title_frame,
            text="Reports",
            font=FONT_TITLE,
            bg=MAIN_BG,
            fg="#263445"
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="System statistics and reports",
            font=FONT_NORMAL,
            bg=MAIN_BG,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(4, 0))

        self.date_filter = ttk.Combobox(
            header,
            values=[
                "Last 30 Days",
                "Last 90 Days",
                "All Time"
            ],
            state="readonly",
            width=16,
            font=FONT_NORMAL
        )

        self.date_filter.set("Last 30 Days")

        self.date_filter.pack(
            side="right",
            padx=(10, 0),
            pady=5
        )

        self.date_filter.bind(
            "<<ComboboxSelected>>",
            self.change_date_range
        )

        export_button = tk.Button(
            header,
            text="↓ Export CSV",
            command=self.export_csv,
            bg="#3b6cf6",
            fg="white",
            activebackground="#2855d9",
            activeforeground="white",
            font=FONT_MEDIUM,
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=9
        )

        export_button.pack(side="right")

    # ==========================================
    # Reusable UI Components
    # ==========================================

    def create_card(self, parent):
        return tk.Frame(
            parent,
            bg=CARD_BG,
            highlightbackground="#e4e8ed",
            highlightthickness=1
        )

    def create_section(self, parent, title, subtitle=None):
        section = self.create_card(parent)

        header = tk.Frame(
            section,
            bg=CARD_BG
        )

        header.pack(
            fill="x",
            padx=16,
            pady=(14, 10)
        )

        tk.Label(
            header,
            text=title,
            font=FONT_SUBTITLE,
            bg=CARD_BG,
            fg="#263445"
        ).pack(side="left")

        if subtitle:
            tk.Label(
                header,
                text=subtitle,
                font=FONT_NORMAL,
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(side="right")

        return section

    def create_summary_card(
        self,
        parent,
        title,
        value,
        subtitle,
        color
    ):
        card = self.create_card(parent)

        tk.Label(
            card,
            text=title,
            font=FONT_MEDIUM,
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(
            anchor="w",
            padx=16,
            pady=(16, 5)
        )

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 23, "bold"),
            bg=CARD_BG,
            fg="#263445"
        ).pack(
            anchor="w",
            padx=16,
            pady=2
        )

        tk.Label(
            card,
            text=subtitle,
            font=FONT_NORMAL,
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(
            anchor="w",
            padx=16,
            pady=(2, 14)
        )

        return card

    def create_progress_row(
        self,
        parent,
        title,
        value,
        total,
        color
    ):
        row = tk.Frame(
            parent,
            bg=CARD_BG
        )

        row.pack(
            fill="x",
            padx=16,
            pady=7
        )

        percentage = (
            value / total * 100
            if total else 0
        )

        top = tk.Frame(
            row,
            bg=CARD_BG
        )

        top.pack(fill="x")

        tk.Label(
            top,
            text=title,
            font=FONT_NORMAL,
            bg=CARD_BG,
            fg="#344054"
        ).pack(side="left")

        tk.Label(
            top,
            text=f"{value} ({percentage:.0f}%)",
            font=FONT_NORMAL,
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(side="right")

        self.create_colored_bar(
            row,
            percentage,
            color
        )

    # ==========================================
    # Summary Cards
    # ==========================================

    def build_summary_cards(
        self,
        equipment,
        reservations,
        maintenance
    ):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        total_equipment = len(equipment)
        total_reservations = len(reservations)

        completed_reservations = self.get_status_count(
            reservations,
            "Completed"
        )

        total_maintenance = len(maintenance)

        active_equipment = sum(
            1
            for item in equipment
            if str(
                self.get_value(item, "status", "")
            ).strip().lower() == "available"
        )

        offline_equipment = (
            total_equipment - active_equipment
        )

        # طلبات الصيانة اللي لسه ماتبدأش (حالتها Open)
        open_maintenance = self.get_status_count(
            maintenance,
            "Open"
        )

        completion_rate = (
            completed_reservations / total_reservations * 100
            if total_reservations else 0
        )

        cards = [
            (
                "Total Equipment",
                total_equipment,
                f"{active_equipment} Available • {offline_equipment} Other",
                "#3b6cf6"
            ),
            (
                "Total Reservations",
                total_reservations,
                self.date_range,
                "#8b5cf6"
            ),
            (
                "Completed",
                completed_reservations,
                f"{completion_rate:.1f}% completion rate",
                "#10b981"
            ),
            (
                "Maintenance",
                total_maintenance,
                f"{open_maintenance} open request(s)",
                "#f59e0b"
            )
        ]

        for column in range(4):
            self.cards_frame.columnconfigure(
                column,
                weight=1
            )

        for index, card_data in enumerate(cards):
            card = self.create_summary_card(
                self.cards_frame,
                *card_data
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 8, 0)
            )

    # ==========================================
    # Reservations Overview
    # ==========================================

    def build_reservations_section(self):
        self.reservations_section = self.create_section(
            self.first_row,
            "Reservations Overview",
            "By status"
        )

        self.reservations_section.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8)
        )

        self.reservations_content = tk.Frame(
            self.reservations_section,
            bg=CARD_BG
        )

        self.reservations_content.pack(
            fill="both",
            expand=True,
            pady=(0, 12)
        )

    def update_reservations_section(self, reservations):
        for widget in self.reservations_content.winfo_children():
            widget.destroy()

        statuses = [
            "Completed",
            "Approved",
            "Pending",
            "Cancelled",
            "Rejected"
        ]

        total = len(reservations)

        for status in statuses:
            count = self.get_status_count(
                reservations,
                status
            )

            self.create_progress_row(
                self.reservations_content,
                status,
                count,
                total,
                self.get_status_color(status)
            )

    # ==========================================
    # Top Equipment
    # ==========================================

    def build_top_equipment_section(self):
        self.top_equipment_section = self.create_section(
            self.first_row,
            "Top Equipment",
            "Most reserved"
        )

        self.top_equipment_section.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(8, 0)
        )

        self.top_equipment_table_frame = tk.Frame(
            self.top_equipment_section,
            bg=CARD_BG
        )

        self.top_equipment_table_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self.top_equipment_table = ttk.Treeview(
            self.top_equipment_table_frame,
            columns=("rank", "name", "reservations"),
            show="headings",
            height=5
        )

        self.top_equipment_table.heading("rank", text="Rank")
        self.top_equipment_table.heading("name", text="Equipment Name")
        self.top_equipment_table.heading("reservations", text="Reservations")

        self.top_equipment_table.column(
            "rank",
            width=65,
            anchor="center"
        )

        self.top_equipment_table.column(
            "name",
            width=230,
            anchor="w"
        )

        self.top_equipment_table.column(
            "reservations",
            width=100,
            anchor="center"
        )

        self.top_equipment_table.pack(
            fill="both",
            expand=True
        )

    def update_top_equipment(self, equipment, reservations):
        equipment_counts = {}

        for item in equipment:
            equipment_id = self.get_value(
                item,
                "equipment_id"
            )

            equipment_name = self.get_value(
                item,
                "name",
                "Unknown Equipment"
            )

            equipment_counts[equipment_id] = {
                "name": equipment_name,
                "count": 0
            }

        for reservation in reservations:
            equipment_id = self.get_value(
                reservation,
                "equipment_id"
            )

            if equipment_id in equipment_counts:
                equipment_counts[equipment_id]["count"] += 1

        sorted_equipment = sorted(
            equipment_counts.values(),
            key=lambda item: item["count"],
            reverse=True
        )

        self.top_equipment_table.delete(
            *self.top_equipment_table.get_children()
        )

        for index, item in enumerate(
            sorted_equipment[:5],
            start=1
        ):
            self.top_equipment_table.insert(
                "",
                "end",
                values=(
                    f"#{index}",
                    item["name"],
                    item["count"]
                )
            )

    # ==========================================
    # Equipment Utilization
    # ==========================================

    def build_utilization_section(self):
        self.utilization_section = self.create_section(
            self.second_row,
            "Equipment Utilization",
            self.date_range
        )

        self.utilization_section.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8)
        )

        self.utilization_content = tk.Frame(
            self.utilization_section,
            bg=CARD_BG
        )

        self.utilization_content.pack(
            fill="both",
            expand=True,
            pady=(0, 12)
        )

    def calculate_utilization(self, equipment, reservations):
        period_start = self.get_period_start()
        period_end = datetime.now()

        if period_start is None:
            reservation_dates = [
                self.parse_datetime(
                    self.get_value(item, "start_time")
                )
                for item in reservations
            ]

            valid_dates = [
                date for date in reservation_dates
                if date is not None
            ]

            period_start = (
                min(valid_dates)
                if valid_dates else period_end
            )

        total_period_hours = max(
            (period_end - period_start).total_seconds() / 3600,
            1
        )

        utilization = []

        for item in equipment:
            equipment_id = self.get_value(
                item,
                "equipment_id"
            )

            equipment_name = self.get_value(
                item,
                "name",
                "Unknown Equipment"
            )

            booked_hours = 0

            for reservation in reservations:
                if self.get_value(
                    reservation,
                    "equipment_id"
                ) != equipment_id:
                    continue

                start = self.parse_datetime(
                    self.get_value(reservation, "start_time")
                )

                end = self.parse_datetime(
                    self.get_value(reservation, "end_time")
                )

                if start is None or end is None:
                    continue

                if end <= period_start or start >= period_end:
                    continue

                actual_start = max(start, period_start)
                actual_end = min(end, period_end)

                booked_hours += max(
                    (actual_end - actual_start).total_seconds() / 3600,
                    0
                )

            percentage = min(
                booked_hours / total_period_hours * 100,
                100
            )

            utilization.append({
                "name": equipment_name,
                "percentage": percentage
            })

        utilization.sort(
            key=lambda item: item["percentage"],
            reverse=True
        )

        return utilization

    def update_utilization_section(self, equipment, reservations):
        for widget in self.utilization_content.winfo_children():
            widget.destroy()

        self.utilization_data = self.calculate_utilization(
            equipment,
            reservations
        )

        for item in self.utilization_data[:5]:
            percentage = item["percentage"]

            color = (
                "#f59e0b"
                if percentage >= 75
                else "#3b6cf6"
            )

            row = tk.Frame(
                self.utilization_content,
                bg=CARD_BG
            )

            row.pack(
                fill="x",
                padx=16,
                pady=7
            )

            header = tk.Frame(
                row,
                bg=CARD_BG
            )

            header.pack(fill="x")

            tk.Label(
                header,
                text=item["name"],
                font=FONT_NORMAL,
                bg=CARD_BG,
                fg="#344054"
            ).pack(side="left")

            tk.Label(
                header,
                text=f"{percentage:.1f}%",
                font=FONT_NORMAL,
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(side="right")

            self.create_colored_bar(
                row,
                percentage,
                color
            )

    # ==========================================
    # Maintenance Overview
    # ==========================================

    def build_maintenance_section(self):
        self.maintenance_section = self.create_section(
            self.second_row,
            "Maintenance Overview",
            "Requests breakdown"
        )

        self.maintenance_section.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(8, 0)
        )

        self.maintenance_content = tk.Frame(
            self.maintenance_section,
            bg=CARD_BG
        )

        self.maintenance_content.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

    def update_maintenance_section(self, maintenance):
        for widget in self.maintenance_content.winfo_children():
            widget.destroy()

        total = len(maintenance)

        # حالات الصيانة المعتمدة في النظام: Open / In Progress / Completed
        open_count = self.get_status_count(
            maintenance,
            "Open"
        )

        in_progress = self.get_status_count(
            maintenance,
            "In Progress"
        )

        completed = self.get_status_count(
            maintenance,
            "Completed"
        )

        summary_frame = tk.Frame(
            self.maintenance_content,
            bg=CARD_BG
        )

        summary_frame.pack(
            fill="x",
            pady=(5, 20)
        )

        summary_items = [
            ("Total Requests", total, "#3b6cf6"),
            ("Open", open_count, "#ef4444"),
            ("In Progress", in_progress, "#f59e0b"),
            ("Completed", completed, "#10b981")
        ]

        for index, (title, value, color) in enumerate(summary_items):
            summary_frame.columnconfigure(
                index,
                weight=1
            )

            box = tk.Frame(
                summary_frame,
                bg="#f8fafc"
            )

            box.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=3,
                ipady=8
            )

            tk.Label(
                box,
                text=str(value),
                font=("Arial", 18, "bold"),
                bg="#f8fafc",
                fg=color
            ).pack(pady=(5, 2))

            tk.Label(
                box,
                text=title,
                font=FONT_NORMAL,
                bg="#f8fafc",
                fg=TEXT_MUTED
            ).pack(pady=(0, 5))

        tk.Label(
            self.maintenance_content,
            text="Status Distribution",
            font=FONT_NORMAL,
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 8))

        bar = tk.Frame(
            self.maintenance_content,
            bg="#edf0f4",
            height=18
        )

        bar.pack(fill="x")
        bar.pack_propagate(False)

        if total > 0:
            segments = [
                (completed, "#10b981"),
                (in_progress, "#f59e0b"),
                (open_count, "#ef4444")
            ]

            current_x = 0

            for count, color in segments:
                if count <= 0:
                    continue

                width = count / total

                segment = tk.Frame(
                    bar,
                    bg=color
                )

                segment.place(
                    relx=current_x,
                    rely=0,
                    relwidth=width,
                    relheight=1
                )

                current_x += width

    # ==========================================
    # Recent Activity
    # ==========================================

    def build_activity_section(self):
        self.activity_table = ttk.Treeview(
            self.activity_frame,
            columns=("type", "details", "date"),
            show="headings",
            height=5
        )

        self.activity_table.heading("type", text="Activity")
        self.activity_table.heading("details", text="Details")
        self.activity_table.heading("date", text="Date")

        self.activity_table.column(
            "type",
            width=180,
            anchor="w"
        )

        self.activity_table.column(
            "details",
            width=500,
            anchor="w"
        )

        self.activity_table.column(
            "date",
            width=180,
            anchor="center"
        )

        self.activity_table.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

    def update_activity_section(self, reservations, maintenance):
        self.activity_table.delete(
            *self.activity_table.get_children()
        )

        activities = []

        for reservation in reservations:
            date = self.parse_datetime(
                self.get_value(reservation, "start_time")
            )

            if date is None:
                continue

            equipment_id = self.get_value(
                reservation,
                "equipment_id"
            )

            user_id = self.get_value(
                reservation,
                "user_id"
            )

            status = self.get_value(
                reservation,
                "status",
                "Unknown"
            )

            equipment_name = self.reservation_service.get_equipment_name(
                equipment_id
            )

            user_name = self.reservation_service.get_user_name(
                user_id
            )

            activities.append({
                "date": date,
                "type": f"Reservation {status}",
                "details": f"{user_name} • {equipment_name}"
            })

        for item in maintenance:
            date = self.parse_datetime(
                self.get_value(item, "reported_at")
            )

            if date is None:
                continue

            equipment_id = self.get_value(
                item,
                "equipment_id"
            )

            equipment_name = self.reservation_service.get_equipment_name(
                equipment_id
            )

            status = self.get_value(
                item,
                "status",
                "Unknown"
            )

            activities.append({
                "date": date,
                "type": f"Maintenance {status}",
                "details": equipment_name
            })

        activities.sort(
            key=lambda item: item["date"],
            reverse=True
        )

        self.activity_data = activities[:10]

        for item in self.activity_data:
            self.activity_table.insert(
                "",
                "end",
                values=(
                    item["type"],
                    item["details"],
                    item["date"].strftime(DATETIME_FORMAT)
                )
            )

    # ==========================================
    # Refresh Report
    # ==========================================

    def refresh_report(self):
        equipment = self.equipment_service.get_all_equipment()

        all_reservations = (
            self.reservation_service.get_all_reservations()
        )

        # الحجوزات بتبدأ في المستقبل (Pending / Approved) فمينفعش نحط حد أقصى
        # للتاريخ، وإلا هتختفي من التقرير.
        # والحجوزات Completed بتفضل ظاهرة حتى لو تاريخها أقدم من الفترة المختارة.
        reservations = [
            item
            for item in all_reservations
            if (
                str(
                    self.get_value(item, "status", "")
                ).strip().lower() == "completed"
                or self.is_since_period_start(
                    self.get_value(item, "start_time")
                )
            )
        ]

        all_maintenance = (
            self.maintenance_service.get_all_maintenance()
        )

        # الصيانة تاريخ الإبلاغ بتاعها في الماضي دايمًا
        maintenance = [
            item
            for item in all_maintenance
            if self.is_in_period(
                self.get_value(item, "reported_at")
            )
        ]

        self.report_data = {
            "equipment": equipment,
            "reservations": reservations,
            "maintenance": maintenance
        }

        self.build_summary_cards(
            equipment,
            reservations,
            maintenance
        )

        self.update_reservations_section(
            reservations
        )

        self.update_top_equipment(
            equipment,
            reservations
        )

        self.update_utilization_section(
            equipment,
            reservations
        )

        self.update_maintenance_section(
            maintenance
        )

        self.update_activity_section(
            reservations,
            maintenance
        )

    def change_date_range(self, event=None):
        self.date_range = self.date_filter.get()
        self.refresh_report()

    # ==========================================
    # Export CSV
    # ==========================================

    def export_csv(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="LabShare_Report.csv"
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow(["LabShare Reports"])
                writer.writerow(["Date Range", self.date_range])
                writer.writerow([])

                writer.writerow(["Summary"])

                writer.writerow([
                    "Total Equipment",
                    len(self.report_data["equipment"])
                ])

                writer.writerow([
                    "Total Reservations",
                    len(self.report_data["reservations"])
                ])

                writer.writerow([
                    "Completed Reservations",
                    self.get_status_count(
                        self.report_data["reservations"],
                        "Completed"
                    )
                ])

                writer.writerow([
                    "Total Maintenance",
                    len(self.report_data["maintenance"])
                ])

                writer.writerow([])

                writer.writerow(["Reservations"])

                writer.writerow([
                    "Reservation ID",
                    "User ID",
                    "Equipment ID",
                    "Start Time",
                    "End Time",
                    "Status"
                ])

                for item in self.report_data["reservations"]:
                    writer.writerow([
                        self.get_value(item, "reservation_id"),
                        self.get_value(item, "user_id"),
                        self.get_value(item, "equipment_id"),
                        self.get_value(item, "start_time"),
                        self.get_value(item, "end_time"),
                        self.get_value(item, "status")
                    ])

                writer.writerow([])
                writer.writerow(["Maintenance"])

                writer.writerow([
                    "Maintenance ID",
                    "Equipment ID",
                    "Description",
                    "Status",
                    "Reported At"
                ])

                for item in self.report_data["maintenance"]:
                    writer.writerow([
                        self.get_value(item, "maintenance_id"),
                        self.get_value(item, "equipment_id"),
                        self.get_value(item, "description"),
                        self.get_value(item, "status"),
                        self.get_value(item, "reported_at")
                    ])

                writer.writerow([])
                writer.writerow(["Equipment Utilization"])

                writer.writerow([
                    "Equipment Name",
                    "Utilization Percentage"
                ])

                for item in self.utilization_data:
                    writer.writerow([
                        item["name"],
                        f"{item['percentage']:.1f}%"
                    ])

                writer.writerow([])
                writer.writerow(["Recent Activity"])

                writer.writerow([
                    "Activity",
                    "Details",
                    "Date"
                ])

                for item in self.activity_data:
                    writer.writerow([
                        item["type"],
                        item["details"],
                        item["date"].strftime(DATETIME_FORMAT)
                    ])

            messagebox.showinfo(
                "Export Successful",
                "The report has been exported successfully."
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                f"Could not export the report:\n{error}"
            )