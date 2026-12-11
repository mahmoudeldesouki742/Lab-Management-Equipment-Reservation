import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

from Config import MAINTENANCE_STATUSES

from UI.theme import (
    MAIN_BG,
    CARD_BG,
    SIDEBAR_BG,
    TEXT_MUTED
)

from UI.components import (
    create_card,
    create_page_header,
    create_search_bar,
    create_data_table,
    populate_data_table,
    get_selected_row,
    apply_status_badges,
    create_primary_button,
    create_secondary_button,
    create_status_badge,
    create_text_input,
    create_combobox
)


class MaintenanceView:

    def __init__(
        self,
        parent,
        current_user,
        maintenance_service,
        equipment_service
    ):

        self.parent = parent
        self.current_user = current_user
        self.maintenance_service = maintenance_service
        self.equipment_service = equipment_service

        self.is_admin = self.current_user.is_admin()

        self.all_maintenance = []
        self.filtered_maintenance = []
        self.selected_maintenance = None

        self.equipment_lookup = {}
        self.equipment_filter_ids = {}

        self.main_frame = tk.Frame(
            self.parent,
            bg=MAIN_BG
        )

        self.main_frame.pack(
            fill="both",
            expand=True
        )

        self.build_page()

    # =====================================================
    # Build Page
    # =====================================================

    def build_page(self):

        header = create_page_header(
            self.main_frame,
            "Maintenance Management",
            "Track and manage equipment maintenance and repairs."
        )

        header.pack(
            fill="x",
            padx=24,
            pady=(20, 15)
        )

        # Statistics

        self.stats_frame = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.stats_frame.pack(
            fill="x",
            padx=18,
            pady=10
        )

        self.stat_labels = {}

        self.create_stat_card(
            self.stats_frame,
            "Total Requests",
            "#3b6cf6"
        )

        self.create_stat_card(
            self.stats_frame,
            "Open",
            "#f59e0b"
        )

        self.create_stat_card(
            self.stats_frame,
            "In Progress",
            "#3b6cf6"
        )

        self.create_stat_card(
            self.stats_frame,
            "Completed",
            "#10b981"
        )

        # Equipment

        try:

            equipment_list = (
                self.equipment_service.get_all_equipment()
            )

            self.equipment_lookup = {
                equipment.equipment_id: equipment.name
                for equipment in equipment_list
            }

            self.equipment_filter_ids = {
                f"{equipment.equipment_id} - {equipment.name}":
                equipment.equipment_id
                for equipment in equipment_list
            }

        except Exception as error:

            self.equipment_lookup = {}
            self.equipment_filter_ids = {}

            messagebox.showerror(
                "Equipment Error",
                str(error),
                parent=self.main_frame
            )

        # Filters

        self.filters_frame = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.filters_frame.pack(
            fill="x",
            padx=24,
            pady=10
        )

        self.search_placeholder = "Search maintenance..."

        self.search_frame, self.search_entry = create_search_bar(
            self.filters_frame,
            self.search_placeholder,
            self.apply_filters
        )

        self.search_frame.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10),
            pady=(17, 0)
        )

        status_values = (
            ["All Statuses"] + list(MAINTENANCE_STATUSES)
        )

        self.status_frame, self.status_combo = create_combobox(
            self.filters_frame,
            "Status",
            status_values,
            width=16
        )

        self.status_frame.pack(
            side="left",
            padx=5
        )

        self.status_combo.current(0)

        equipment_values = (
            ["All Equipment"] + list(self.equipment_filter_ids.keys())
        )

        self.equipment_frame, self.equipment_combo = create_combobox(
            self.filters_frame,
            "Equipment",
            equipment_values,
            width=22
        )

        self.equipment_frame.pack(
            side="left",
            padx=5
        )

        self.equipment_combo.current(0)

        self.reset_button = create_secondary_button(
            self.filters_frame,
            "Reset Filters",
            self.reset_filters
        )

        self.reset_button.pack(
            side="left",
            padx=(10, 0),
            pady=(17, 0)
        )

        if self.is_admin:

            self.new_maintenance_button = create_primary_button(
                self.filters_frame,
                "+ New Maintenance",
                self.open_new_maintenance
            )

            self.new_maintenance_button.pack(
                side="right",
                padx=(10, 0),
                pady=(17, 0)
            )

        self.status_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )

        self.equipment_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )

        # Maintenance Table

        self.table_card = create_card(
            self.main_frame,
            padding=16
        )

        self.table_card.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=10
        )

        tk.Label(
            self.table_card,
            text="Maintenance Records",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        columns = (
            "maintenance_id",
            "equipment",
            "description",
            "reported_by",
            "reported_at",
            "status",
            "actions"
        )

        headings = (
            "#",
            "Equipment",
            "Description",
            "Reported By",
            "Reported At",
            "Status",
            "Actions"
        )

        self.table_frame, self.maintenance_table = create_data_table(
            self.table_card,
            columns,
            headings=headings,
            height=10
        )

        self.table_frame.pack(
            fill="both",
            expand=True
        )

        self.maintenance_table.column("maintenance_id", width=45, anchor="center")
        self.maintenance_table.column("equipment", width=130, anchor="center")
        self.maintenance_table.column("description", width=190, anchor="center")
        self.maintenance_table.column("reported_by", width=120, anchor="center")
        self.maintenance_table.column("reported_at", width=150, anchor="center")
        self.maintenance_table.column("status", width=120, anchor="center")
        self.maintenance_table.column("actions", width=75, anchor="center")

        apply_status_badges(
            self.maintenance_table,
            status_column="status"
        )

        self.maintenance_table.bind(
            "<<TreeviewSelect>>",
            self.on_maintenance_select
        )

        self.maintenance_table.bind(
            "<ButtonRelease-1>",
            self.on_view_click
        )

        # Details

        self.build_details_section()

        self.load_statistics()

    # =====================================================
    # Details Section
    # =====================================================

    def build_details_section(self):

        self.details_card = create_card(
            self.main_frame,
            padding=16
        )

        self.details_card.pack(
            fill="x",
            padx=24,
            pady=(5, 20)
        )

        tk.Label(
            self.details_card,
            text="Maintenance Details",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        self.details_grid = tk.Frame(
            self.details_card,
            bg=CARD_BG
        )

        self.details_grid.pack(fill="x")

        for column in range(3):
            self.details_grid.grid_columnconfigure(
                column,
                weight=1
            )

        details = [
            ("Maintenance ID", "maintenance_id"),
            ("Equipment", "equipment"),
            ("Reported By", "reported_by"),
            ("Reported At", "reported_at"),
            ("Completed At", "completed_at"),
            ("Description", "description")
        ]

        self.detail_labels = {}

        for index, (title, key) in enumerate(details):

            row = index // 3
            column = index % 3

            field = tk.Frame(
                self.details_grid,
                bg=CARD_BG
            )

            field.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=10,
                pady=10
            )

            tk.Label(
                field,
                text=title,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=("Arial", 9)
            ).pack(anchor="w")

            value_label = tk.Label(
                field,
                text="Select a maintenance record",
                bg=CARD_BG,
                fg=SIDEBAR_BG,
                font=("Arial", 10, "bold"),
                anchor="w",
                wraplength=200,
                justify="left"
            )

            value_label.pack(
                anchor="w",
                pady=(5, 0)
            )

            self.detail_labels[key] = value_label

        status_frame = tk.Frame(
            self.details_grid,
            bg=CARD_BG
        )

        status_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        tk.Label(
            status_frame,
            text="Status",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 9)
        ).pack(anchor="w")

        self.status_badge_container = tk.Frame(
            status_frame,
            bg=CARD_BG
        )

        self.status_badge_container.pack(
            anchor="w",
            pady=(5, 0)
        )

        if self.is_admin:

            self.actions_frame = tk.Frame(
                self.details_card,
                bg=CARD_BG
            )

            self.actions_frame.pack(
                fill="x",
                pady=(15, 0)
            )

            self.complete_button = create_primary_button(
                self.actions_frame,
                "Mark Completed",
                self.complete_selected_maintenance
            )

            self.complete_button.pack(
                side="right",
                padx=5
            )

            self.complete_button.configure(
                state="disabled"
            )

            # NEW: change status button in the main details card
            self.change_status_button = create_secondary_button(
                self.actions_frame,
                "Change Status",
                self.change_selected_status
            )

            self.change_status_button.pack(
                side="right",
                padx=5
            )

            self.change_status_button.configure(
                state="disabled"
            )

        self.update_maintenance_details(None)

    # =====================================================
    # Update Details
    # =====================================================

    def update_maintenance_details(self, maintenance):

        for widget in self.status_badge_container.winfo_children():
            widget.destroy()

        if maintenance is None:

            for label in self.detail_labels.values():
                label.configure(
                    text="Select a maintenance record"
                )

            tk.Label(
                self.status_badge_container,
                text="Not selected",
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(anchor="w")

            return

        equipment_name = self.equipment_lookup.get(
            maintenance.equipment_id,
            f"Equipment #{maintenance.equipment_id}"
        )

        reporter_id = getattr(
            maintenance,
            "reported_by",
            None
        )

        values = {
            "maintenance_id": f"#{maintenance.maintenance_id}",
            "equipment": equipment_name,
            "reported_by": (
                f"User #{reporter_id}"
                if reporter_id is not None
                else "Unknown User"
            ),
            "reported_at": self.format_date(maintenance.reported_at),
            "completed_at": (
                self.format_date(maintenance.completed_at)
                if maintenance.completed_at
                else "Not completed"
            ),
            "description": maintenance.description
        }

        for key, value in values.items():
            self.detail_labels[key].configure(text=str(value))

        status_badge = create_status_badge(
            self.status_badge_container,
            maintenance.status
        )

        status_badge.pack(anchor="w")

    # =====================================================
    # Date Formatting
    # =====================================================

    def format_date(self, value):

        if not value:
            return "Not available"

        try:
            return datetime.strptime(
                str(value),
                "%Y-%m-%d %H:%M"
            ).strftime("%b %d, %Y %I:%M %p")

        except (ValueError, TypeError):
            return str(value)

    # =====================================================
    # New Maintenance
    # =====================================================

    def open_new_maintenance(self):

        if not self.is_admin:
            return

        try:

            equipment_list = (
                self.equipment_service.get_all_equipment()
            )

            available_equipment = [
                equipment for equipment in equipment_list
                if equipment.status != "Retired"
            ]

        except Exception as error:

            messagebox.showerror(
                "Equipment Error",
                str(error),
                parent=self.main_frame
            )
            return

        if not available_equipment:

            messagebox.showwarning(
                "No Equipment",
                "There is no equipment available for maintenance reporting.",
                parent=self.main_frame
            )
            return

        equipment_options = [
            f"{equipment.equipment_id} - {equipment.name}"
            for equipment in available_equipment
        ]

        equipment_ids = {
            f"{equipment.equipment_id} - {equipment.name}":
            equipment.equipment_id
            for equipment in available_equipment
        }

        window = tk.Toplevel(self.main_frame)
        window.title("New Maintenance")
        window.geometry("480x400")
        window.configure(bg=MAIN_BG)
        window.resizable(False, False)

        window.transient(self.main_frame.winfo_toplevel())
        window.grab_set()

        form_card = create_card(
            window,
            padding=20
        )

        form_card.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Label(
            form_card,
            text="Report New Maintenance",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w",
            pady=(0, 10)
        )

        tk.Label(
            form_card,
            text=f"Reported By: {self.current_user.full_name}",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 10)
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        equipment_frame, equipment_combo = create_combobox(
            form_card,
            "Equipment",
            equipment_options
        )

        equipment_frame.pack(
            fill="x",
            pady=8
        )

        equipment_combo.current(0)

        description_frame, description_entry = create_text_input(
            form_card,
            "Problem Description",
            width=40
        )

        description_frame.pack(
            fill="x",
            pady=8
        )

        buttons_frame = tk.Frame(
            form_card,
            bg=CARD_BG
        )

        buttons_frame.pack(
            fill="x",
            pady=(25, 0)
        )

        def save_maintenance():

            selected_equipment = equipment_combo.get()
            description = description_entry.get().strip()

            equipment_id = equipment_ids.get(selected_equipment)

            if equipment_id is None:

                messagebox.showwarning(
                    "Missing Information",
                    "Please select equipment.",
                    parent=window
                )
                return

            if not description:

                messagebox.showwarning(
                    "Missing Information",
                    "Problem description is required.",
                    parent=window
                )
                return

            maintenance_data = {
                "equipment_id": equipment_id,
                "reported_by": self.current_user.user_id,
                "description": description
            }

            try:

                self.maintenance_service.create_maintenance(
                    maintenance_data
                )

            except Exception as error:

                messagebox.showerror(
                    "Maintenance Error",
                    str(error),
                    parent=window
                )
                return

            window.destroy()

            self.load_statistics()
            self.reset_filters()
            self.update_maintenance_details(None)

            messagebox.showinfo(
                "Success",
                "Maintenance request created successfully.",
                parent=self.main_frame
            )

        create_primary_button(
            buttons_frame,
            "Submit Request",
            save_maintenance
        ).pack(side="right", padx=5)

        create_secondary_button(
            buttons_frame,
            "Cancel",
            window.destroy
        ).pack(side="right", padx=5)

    # =====================================================
    # Filters
    # =====================================================

    def apply_filters(self, keyword=None):

        if keyword is None:

            keyword = self.search_entry.get().strip()

            if keyword == self.search_placeholder:
                keyword = ""

        selected_status = self.status_combo.get()
        selected_equipment = self.equipment_combo.get()

        selected_equipment_id = self.equipment_filter_ids.get(
            selected_equipment
        )

        filtered_list = []

        for maintenance in self.all_maintenance:

            if (
                selected_status != "All Statuses"
                and maintenance.status != selected_status
            ):
                continue

            if (
                selected_equipment != "All Equipment"
                and maintenance.equipment_id != selected_equipment_id
            ):
                continue

            equipment_name = self.equipment_lookup.get(
                maintenance.equipment_id,
                ""
            )

            reporter_id = getattr(
                maintenance,
                "reported_by",
                ""
            )

            searchable_text = (
                str(maintenance.maintenance_id) + " " +
                str(maintenance.description) + " " +
                str(equipment_name) + " " +
                str(reporter_id)
            )

            if keyword and keyword.lower() not in searchable_text.lower():
                continue

            filtered_list.append(maintenance)

        self.filtered_maintenance = filtered_list

        if hasattr(self, "maintenance_table"):

            self.display_maintenance(filtered_list)

            self.selected_maintenance = None
            self.update_maintenance_details(None)

            if self.is_admin:
                self.complete_button.configure(state="disabled")
                self.change_status_button.configure(state="disabled")

    def reset_filters(self):

        self.search_entry.delete(0, "end")
        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.configure(foreground=TEXT_MUTED)

        self.status_combo.current(0)
        self.equipment_combo.current(0)

        self.apply_filters("")

    # =====================================================
    # Display Maintenance
    # =====================================================

    def display_maintenance(self, maintenance_list):

        rows = []

        self.filtered_maintenance = maintenance_list

        for maintenance in maintenance_list:

            equipment_name = self.equipment_lookup.get(
                maintenance.equipment_id,
                f"Equipment #{maintenance.equipment_id}"
            )

            reporter_name = getattr(
                maintenance,
                "reporter_name",
                None
            )

            if not reporter_name:

                reporter_id = getattr(
                    maintenance,
                    "reported_by",
                    None
                )

                reporter_name = (
                    f"User #{reporter_id}"
                    if reporter_id is not None
                    else "Unknown User"
                )

            rows.append((
                maintenance.maintenance_id,
                equipment_name,
                maintenance.description,
                reporter_name,
                self.format_date(maintenance.reported_at),
                maintenance.status,
                "View"
            ))

        populate_data_table(
            self.maintenance_table,
            rows
        )

    # =====================================================
    # View Button
    # =====================================================

    def on_view_click(self, event):

        row_id = self.maintenance_table.identify_row(event.y)
        column = self.maintenance_table.identify_column(event.x)

        if not row_id:
            return

        columns = self.maintenance_table["columns"]

        try:
            column_index = int(column.replace("#", "")) - 1
        except (ValueError, TypeError):
            return

        if column_index < 0 or column_index >= len(columns):
            return

        if columns[column_index] != "actions":
            return

        values = self.maintenance_table.item(
            row_id,
            "values"
        )

        if not values:
            return

        try:
            maintenance_id = int(values[0])
        except (ValueError, TypeError):
            return

        maintenance = next(
            (
                item for item in self.filtered_maintenance
                if item.maintenance_id == maintenance_id
            ),
            None
        )

        if maintenance:
            self.open_maintenance_details(maintenance)

    # =====================================================
    # Maintenance Details Window
    # =====================================================

    def open_maintenance_details(self, maintenance):

        window = tk.Toplevel(self.main_frame)
        window.title(f"Maintenance #{maintenance.maintenance_id}")
        window.geometry("500x520")
        window.configure(bg=MAIN_BG)
        window.resizable(False, False)

        window.transient(self.main_frame.winfo_toplevel())
        window.grab_set()

        card = create_card(
            window,
            padding=20
        )

        card.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Label(
            card,
            text="Maintenance Details",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        equipment_name = self.equipment_lookup.get(
            maintenance.equipment_id,
            f"Equipment #{maintenance.equipment_id}"
        )

        reporter_id = getattr(
            maintenance,
            "reported_by",
            None
        )

        details = [
            ("Maintenance ID", f"#{maintenance.maintenance_id}"),
            ("Equipment", equipment_name),
            (
                "Reported By",
                f"User #{reporter_id}"
                if reporter_id is not None
                else "Unknown User"
            ),
            ("Reported At", self.format_date(maintenance.reported_at)),
            (
                "Completed At",
                self.format_date(maintenance.completed_at)
                if maintenance.completed_at
                else "Not completed"
            ),
            ("Description", maintenance.description)
        ]

        for label_text, value in details:

            frame = tk.Frame(
                card,
                bg=CARD_BG
            )

            frame.pack(
                fill="x",
                pady=4
            )

            tk.Label(
                frame,
                text=label_text,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=("Arial", 9)
            ).pack(anchor="w")

            tk.Label(
                frame,
                text=str(value),
                bg=CARD_BG,
                fg=SIDEBAR_BG,
                font=("Arial", 10, "bold"),
                wraplength=420,
                justify="left"
            ).pack(
                anchor="w",
                pady=(2, 0)
            )

        # Current Status

        tk.Label(
            card,
            text=f"Current Status: {maintenance.status}",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 11, "bold")
        ).pack(
            anchor="w",
            pady=(12, 8)
        )

        # Action Buttons

        buttons_frame = tk.Frame(
            card,
            bg=CARD_BG
        )

        buttons_frame.pack(
            fill="x",
            pady=(15, 0)
        )

        if self.is_admin and maintenance.status != "Completed":

            create_primary_button(
                buttons_frame,
                "Change Status",
                lambda: self.open_change_status_window(
                    maintenance,
                    window
                )
            ).pack(
                side="left",
                padx=5
            )

        create_secondary_button(
            buttons_frame,
            "Close",
            window.destroy
        ).pack(
            side="right",
            padx=5
        )

    # =====================================================
    # Change Status (from main details card)
    # =====================================================

    def change_selected_status(self):

        if not self.is_admin:
            return

        if self.selected_maintenance is None:
            return

        self.open_change_status_window(
            self.selected_maintenance,
            None
        )

    # =====================================================
    # Change Status Window
    # =====================================================

    def open_change_status_window(self, maintenance, details_window=None):

        if not self.is_admin:
            return

        if maintenance.status == "Completed":
            messagebox.showinfo(
                "Change Status",
                "A completed maintenance request cannot be changed.",
                parent=self.main_frame
            )
            return

        # Every status except the current one
        available_statuses = [
            status for status in MAINTENANCE_STATUSES
            if status != maintenance.status
        ]

        if not available_statuses:
            return

        owner_window = (
            details_window
            if details_window is not None
            else self.main_frame.winfo_toplevel()
        )

        status_window = tk.Toplevel(owner_window)
        status_window.title("Change Maintenance Status")
        status_window.geometry("380x260")
        status_window.configure(bg=MAIN_BG)
        status_window.resizable(False, False)

        status_window.transient(owner_window)
        status_window.grab_set()

        card = create_card(
            status_window,
            padding=20
        )

        card.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Label(
            card,
            text="Change Maintenance Status",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 15, "bold")
        ).pack(
            anchor="w",
            pady=(0, 10)
        )

        tk.Label(
            card,
            text=f"Current Status: {maintenance.status}",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 10)
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        tk.Label(
            card,
            text="Select New Status",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        status_var = tk.StringVar(
            value=available_statuses[0]
        )

        status_selector = ttk.Combobox(
            card,
            textvariable=status_var,
            values=available_statuses,
            state="readonly"
        )

        status_selector.pack(
            fill="x",
            pady=(0, 15)
        )

        status_selector.current(0)

        buttons_frame = tk.Frame(
            card,
            bg=CARD_BG
        )

        buttons_frame.pack(
            fill="x"
        )

        def save_status():

            new_status = status_var.get()

            if not new_status or new_status == maintenance.status:

                messagebox.showinfo(
                    "No Changes",
                    "Please select a different status.",
                    parent=status_window
                )
                return

            if new_status == "Completed":

                confirm = messagebox.askyesno(
                    "Confirm Completion",
                    "Are you sure you want to mark this maintenance "
                    "as completed?",
                    parent=status_window
                )

                if not confirm:
                    return

            try:

                self.maintenance_service.update_maintenance_status(
                    maintenance.maintenance_id,
                    new_status
                )

            except Exception as error:

                messagebox.showerror(
                    "Maintenance Error",
                    str(error),
                    parent=status_window
                )
                return

            status_window.destroy()

            if details_window is not None:
                details_window.destroy()

            self.selected_maintenance = None

            self.load_statistics()
            self.apply_filters()

            messagebox.showinfo(
                "Success",
                "Maintenance status updated successfully.",
                parent=self.main_frame
            )

        create_primary_button(
            buttons_frame,
            "Save Status",
            save_status
        ).pack(
            side="right",
            padx=5
        )

        create_secondary_button(
            buttons_frame,
            "Cancel",
            status_window.destroy
        ).pack(
            side="right",
            padx=5
        )

    # =====================================================
    # Select Maintenance
    # =====================================================

    def on_maintenance_select(self, event=None):

        selected = get_selected_row(
            self.maintenance_table
        )

        if selected is None:

            self.selected_maintenance = None
            self.update_maintenance_details(None)

            if self.is_admin:
                self.complete_button.configure(state="disabled")
                self.change_status_button.configure(state="disabled")

            return

        maintenance_id = int(selected[0])

        self.selected_maintenance = next(
            (
                maintenance
                for maintenance in self.filtered_maintenance
                if maintenance.maintenance_id == maintenance_id
            ),
            None
        )

        self.update_maintenance_details(
            self.selected_maintenance
        )

        if self.is_admin:

            if (
                self.selected_maintenance is None
                or self.selected_maintenance.status == "Completed"
            ):
                button_state = "disabled"
            else:
                button_state = "normal"

            self.complete_button.configure(
                state=button_state
            )

            self.change_status_button.configure(
                state=button_state
            )

    # =====================================================
    # Complete Maintenance
    # =====================================================

    def complete_selected_maintenance(self):

        if not self.is_admin:
            return

        if self.selected_maintenance is None:
            return

        maintenance = self.selected_maintenance

        if maintenance.status == "Completed":

            messagebox.showwarning(
                "Complete Maintenance",
                "This maintenance request is already completed.",
                parent=self.main_frame
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Completion",
            "Are you sure you want to mark this maintenance as completed?",
            parent=self.main_frame
        )

        if not confirm:
            return

        try:

            self.maintenance_service.complete_maintenance(
                maintenance.maintenance_id
            )

        except Exception as error:

            messagebox.showerror(
                "Maintenance Error",
                str(error),
                parent=self.main_frame
            )
            return

        self.selected_maintenance = None

        self.load_statistics()
        self.apply_filters()
        self.update_maintenance_details(None)

        self.complete_button.configure(
            state="disabled"
        )

        self.change_status_button.configure(
            state="disabled"
        )

        messagebox.showinfo(
            "Success",
            "Maintenance completed successfully.",
            parent=self.main_frame
        )

    # =====================================================
    # Statistics Card
    # =====================================================

    def create_stat_card(self, parent, title, accent_color):

        card = create_card(
            parent,
            padding=16,
            background=CARD_BG
        )

        card.configure(
            highlightthickness=1,
            highlightbackground="#e5e7eb"
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        tk.Frame(
            card,
            bg=accent_color,
            height=4
        ).pack(
            fill="x",
            pady=(0, 12)
        )

        tk.Label(
            card,
            text=title,
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 10)
        ).pack(anchor="w")

        value_label = tk.Label(
            card,
            text="0",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 23, "bold")
        )

        value_label.pack(
            anchor="w",
            pady=(8, 0)
        )

        self.stat_labels[title] = value_label

    # =====================================================
    # Load Statistics
    # =====================================================

    def load_statistics(self):

        try:

            maintenance_list = (
                self.maintenance_service.get_all_maintenance()
            )

            self.all_maintenance = maintenance_list
            self.filtered_maintenance = maintenance_list

            statistics = {
                "Total Requests": len(maintenance_list),

                "Open": sum(
                    1 for maintenance in maintenance_list
                    if maintenance.status == "Open"
                ),

                "In Progress": sum(
                    1 for maintenance in maintenance_list
                    if maintenance.status == "In Progress"
                ),

                "Completed": sum(
                    1 for maintenance in maintenance_list
                    if maintenance.status == "Completed"
                )
            }

            for title, value in statistics.items():

                self.stat_labels[title].configure(
                    text=str(value)
                )

            self.display_maintenance(
                self.all_maintenance
            )

        except Exception as error:

            messagebox.showerror(
                "Maintenance Error",
                str(error),
                parent=self.main_frame
            )