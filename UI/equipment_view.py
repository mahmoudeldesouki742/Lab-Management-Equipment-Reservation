import tkinter as tk
from tkinter import ttk, messagebox
from Config import EQUIPMENT_STATUSES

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
    create_combobox,
    create_data_table,
    populate_data_table,
    get_selected_row,
    create_text_input,
    create_status_badge,
    apply_status_badges,
    create_primary_button,
    create_secondary_button,
    create_danger_button
)


class EquipmentView:

    def __init__(
        self,
        parent,
        current_user,
        equipment_service
    ):

        self.parent = parent
        self.current_user = current_user
        self.equipment_service = equipment_service

        # Check user permissions
        self.is_admin = self.current_user.is_admin()

        # Create the main container
        self.main_frame = tk.Frame(
            self.parent,
            bg=MAIN_BG
        )

        self.main_frame.pack(
            fill="both",
            expand=True
        )

        # Build the page
        self.build_page()
     
     
    def open_add_equipment(self):

        # Check admin permissions
        if not self.is_admin:
            return

        # Get available categories
        try:

            categories = self.equipment_service.get_all_categories()

        except Exception as error:

            messagebox.showerror(
                "Category Error",
                str(error),
                parent=self.main_frame
            )
            return

        # Check available categories
        if not categories:

            messagebox.showwarning(
                "No Categories",
                "Please create a category before adding equipment.",
                parent=self.main_frame
            )
            return

        # Create add equipment window
        window = tk.Toplevel(self.main_frame)

        window.title("Add Equipment")
        window.geometry("480x570")
        window.configure(bg=MAIN_BG)
        window.resizable(False, False)

        window.transient(self.main_frame.winfo_toplevel())
        window.grab_set()

        # Create form card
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

        # Create window title
        tk.Label(
            form_card,
            text="Add New Equipment",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

        # Equipment name field
        name_frame, name_entry = create_text_input(
            form_card,
            "Equipment Name"
        )

        name_frame.pack(
            fill="x",
            pady=8
        )

        # Category field
        category_names = [
            category.name for category in categories
        ]

        category_frame, category_combo = create_combobox(
            form_card,
            "Category",
            category_names
        )

        category_frame.pack(
            fill="x",
            pady=8
        )

        category_combo.current(0)

        # Serial number field
        serial_frame, serial_entry = create_text_input(
            form_card,
            "Serial Number"
        )

        serial_frame.pack(
            fill="x",
            pady=8
        )

        # Location field
        location_frame, location_entry = create_text_input(
            form_card,
            "Location"
        )

        location_frame.pack(
            fill="x",
            pady=8
        )

        # Description field
        description_frame, description_entry = create_text_input(
            form_card,
            "Description"
        )

        description_frame.pack(
            fill="x",
            pady=8
        )

        # Create buttons container
        buttons_frame = tk.Frame(
            form_card,
            bg=CARD_BG
        )

        buttons_frame.pack(
            fill="x",
            pady=(20, 0)
        )

        # Save equipment
        def save_equipment():

            # Get form values
            name = name_entry.get().strip()
            category_name = category_combo.get()

            if not name:

                messagebox.showwarning(
                    "Missing Information",
                    "Equipment name is required.",
                    parent=window
                )
                return

            # Find selected category ID
            selected_category = next(
                (
                    category for category in categories
                    if category.name == category_name
                ),
                None
            )

            if selected_category is None:
                return

            # Prepare equipment data
            equipment_data = {
                "name": name,
                "category_id": selected_category.category_id,
                "serial_number": serial_entry.get().strip() or None,
                "location": location_entry.get().strip() or None,
                "description": description_entry.get().strip() or None
            }

            try:

                # Create equipment
                self.equipment_service.create_equipment(
                    equipment_data
                )

            except Exception as error:

                messagebox.showerror(
                    "Add Equipment Error",
                    str(error),
                    parent=window
                )
                return

            # Close the window
            window.destroy()

            # Refresh equipment data
            self.load_statistics()
            self.reset_filters()
            self.update_equipment_details(None)

            messagebox.showinfo(
                "Success",
                "Equipment added successfully.",
                parent=self.main_frame
            )

        # Create save button
        create_primary_button(
            buttons_frame,
            "Save Equipment",
            save_equipment
        ).pack(
            side="right",
            padx=5
        )

        # Create cancel button
        create_secondary_button(
            buttons_frame,
            "Cancel",
            window.destroy
        ).pack(
            side="right",
            padx=5
        )
        
    
    def open_edit_equipment(self):

        # Check admin permissions
        if not self.is_admin:
            return

        # Check selected equipment
        if self.selected_equipment is None:
            return

        equipment = self.selected_equipment

        if equipment.is_retired():

            messagebox.showwarning(
                "Edit Equipment",
                "Retired equipment cannot be updated.",
                parent=self.main_frame
            )
            return

        # Get available categories
        try:

            categories = self.equipment_service.get_all_categories()

        except Exception as error:

            messagebox.showerror(
                "Category Error",
                str(error),
                parent=self.main_frame
            )
            return

        # Check available categories
        if not categories:
            return

        # Create edit equipment window
        window = tk.Toplevel(self.main_frame)

        window.title("Edit Equipment")
        window.geometry("480x570")
        window.configure(bg=MAIN_BG)
        window.resizable(False, False)

        window.transient(self.main_frame.winfo_toplevel())
        window.grab_set()

        # Create form card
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

        # Create window title
        tk.Label(
            form_card,
            text="Edit Equipment",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 18, "bold")
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

        # Equipment name field
        name_frame, name_entry = create_text_input(
            form_card,
            "Equipment Name"
        )

        name_frame.pack(fill="x", pady=8)
        name_entry.insert(0, equipment.name)

        # Category field
        category_names = [
            category.name for category in categories
        ]

        category_frame, category_combo = create_combobox(
            form_card,
            "Category",
            category_names
        )

        category_frame.pack(fill="x", pady=8)
        category_combo.set(equipment.category_name)

        # Serial number field
        serial_frame, serial_entry = create_text_input(
            form_card,
            "Serial Number"
        )

        serial_frame.pack(fill="x", pady=8)
        serial_entry.insert(
            0,
            equipment.serial_number or ""
        )

        # Location field
        location_frame, location_entry = create_text_input(
            form_card,
            "Location"
        )

        location_frame.pack(fill="x", pady=8)
        location_entry.insert(
            0,
            equipment.location or ""
        )

        # Description field
        description_frame, description_entry = create_text_input(
            form_card,
            "Description"
        )

        description_frame.pack(fill="x", pady=8)
        description_entry.insert(
            0,
            equipment.description or ""
        )

        # Create buttons container
        buttons_frame = tk.Frame(
            form_card,
            bg=CARD_BG
        )

        buttons_frame.pack(
            fill="x",
            pady=(20, 0)
        )

        # Save updated equipment
        def save_changes():

            # Get form values
            name = name_entry.get().strip()
            category_name = category_combo.get()

            if not name:

                messagebox.showwarning(
                    "Missing Information",
                    "Equipment name is required.",
                    parent=window
                )
                return

            # Find selected category
            selected_category = next(
                (
                    category for category in categories
                    if category.name == category_name
                ),
                None
            )

            if selected_category is None:

                messagebox.showwarning(
                    "Invalid Category",
                    "Please select a valid category.",
                    parent=window
                )
                return

            # Prepare updated equipment data
            equipment_data = {
                "name": name,
                "category_id": selected_category.category_id,
                "serial_number": serial_entry.get().strip() or None,
                "location": location_entry.get().strip() or None,
                "description": description_entry.get().strip() or None
            }

            try:

                # Update equipment
                self.equipment_service.update_equipment(
                    equipment.equipment_id,
                    equipment_data
                )

            except Exception as error:

                messagebox.showerror(
                    "Update Equipment Error",
                    str(error),
                    parent=window
                )
                return

            # Close the window
            window.destroy()

            # Refresh equipment data
            self.load_statistics()
            self.apply_filters()
            self.update_equipment_details(None)

            messagebox.showinfo(
                "Success",
                "Equipment updated successfully.",
                parent=self.main_frame
            )

        # Create save button
        create_primary_button(
            buttons_frame,
            "Save Changes",
            save_changes
        ).pack(
            side="right",
            padx=5
        )

        # Create cancel button
        create_secondary_button(
            buttons_frame,
            "Cancel",
            window.destroy
        ).pack(
            side="right",
            padx=5
        )
    
    def retire_selected_equipment(self):

        # Check admin permissions
        if not self.is_admin:
            return

        # Check selected equipment
        if self.selected_equipment is None:
            return

        equipment = self.selected_equipment

        # Check equipment status
        if equipment.is_retired():

            messagebox.showwarning(
                "Retire Equipment",
                "This equipment is already retired.",
                parent=self.main_frame
            )
            return

        # Confirm retirement
        confirm = messagebox.askyesno(
            "Confirm Retirement",
            f"Are you sure you want to retire {equipment.name}?",
            parent=self.main_frame
        )

        if not confirm:
            return

        try:

            # Retire equipment
            self.equipment_service.retire_equipment(
                equipment.equipment_id
            )

        except Exception as error:

            messagebox.showerror(
                "Retire Equipment Error",
                str(error),
                parent=self.main_frame
            )
            return

        # Refresh equipment data
        self.load_statistics()
        self.apply_filters()
        self.update_equipment_details(None)

        messagebox.showinfo(
            "Success",
            "Equipment retired successfully.",
            parent=self.main_frame
        )

    def apply_filters(self, keyword=None):

        # Get the search keyword
        if keyword is None:

            keyword = self.search_entry.get().strip()

            if keyword == self.search_placeholder:
                keyword = ""

        try:

            # Search equipment by keyword
            equipment_list = self.equipment_service.search_equipment(
                keyword
            )

            # Get selected filter values
            selected_category = self.category_combo.get()
            selected_status = self.status_combo.get()

            # Filter by category
            if selected_category != "All Categories":

                equipment_list = [
                    equipment for equipment in equipment_list
                    if equipment.category_name == selected_category
                ]

            # Filter by status
            if selected_status != "All Statuses":

                equipment_list = [
                    equipment for equipment in equipment_list
                    if equipment.status == selected_status
                ]

            # Store filtered equipment
            self.filtered_equipment = equipment_list

            # Update the table if it exists
            if hasattr(self, "equipment_table"):
                self.display_equipment(equipment_list)

        except Exception as error:

            messagebox.showerror(
                "Search Error",
                str(error),
                parent=self.main_frame
            )
            
    
    def display_equipment(self, equipment_list):

        # Prepare table rows
        rows = []

        self.filtered_equipment = equipment_list

        for equipment in equipment_list:

            rows.append((
                equipment.equipment_id,
                equipment.name,
                equipment.category_name or "",
                equipment.location or "",
                equipment.status,
                "View"
            ))

        # Update equipment table
        populate_data_table(
            self.equipment_table,
            rows
        )

    def on_equipment_select(self, event=None):

        # Get selected equipment row
        selected = get_selected_row(
            self.equipment_table
        )

        if selected is None:

            self.selected_equipment = None

            self.update_equipment_details(None)

            if self.is_admin:

                self.edit_button.configure(
                    state="disabled"
                )

                self.retire_button.configure(
                    state="disabled"
                )

            return

        # Get selected equipment ID
        equipment_id = int(selected[0])

        # Find selected equipment
        self.selected_equipment = next(
            (
                equipment for equipment in self.filtered_equipment
                if equipment.equipment_id == equipment_id
            ),
            None
        )

        # Update equipment details
        self.update_equipment_details(
            self.selected_equipment
        )

        # Update action buttons
        if self.is_admin:

            button_state = "normal"

            if (
                self.selected_equipment is None
                or self.selected_equipment.is_retired()
            ):
                button_state = "disabled"

            self.edit_button.configure(
                state=button_state
            )

            self.retire_button.configure(
                state=button_state
            )
            
    def on_view_click(self, event):

        # Identify clicked row and column
        row_id = self.equipment_table.identify_row(event.y)
        column = self.equipment_table.identify_column(event.x)

        if not row_id:
            return

        # Check whether the Actions column was clicked
        columns = self.equipment_table["columns"]

        try:
            column_index = int(column.replace("#", "")) - 1
        except (ValueError, TypeError):
            return

        if column_index < 0 or column_index >= len(columns):
            return

        if columns[column_index] != "actions":
            return

        # Get selected row values
        values = self.equipment_table.item(
            row_id,
            "values"
        )

        if not values:
            return

        try:
            equipment_id = int(values[0])
        except (ValueError, TypeError):
            return

        # Find equipment
        equipment = next(
            (
                item for item in self.filtered_equipment
                if item.equipment_id == equipment_id
            ),
            None
        )

        # Open equipment details
        if equipment:
            self.open_equipment_details(equipment)
              
    
    def open_equipment_details(self, equipment):

        # Create equipment details window
        window = tk.Toplevel(self.main_frame)

        window.title(f"Equipment #{equipment.equipment_id}")
        window.geometry("500x460")
        window.configure(bg=MAIN_BG)
        window.resizable(False, False)

        window.transient(self.main_frame.winfo_toplevel())
        window.grab_set()

        # Create details card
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

        # Create window title
        tk.Label(
            card,
            text="Equipment Details",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        # Define equipment details
        details = [
            ("Equipment ID", f"#{equipment.equipment_id}"),
            ("Equipment Name", equipment.name),
            ("Category", equipment.category_name or "Not specified"),
            ("Serial Number", equipment.serial_number or "Not specified"),
            ("Location", equipment.location or "Not specified"),
            (
                "Description",
                equipment.description or "No description available"
            )
        ]

        # Display equipment information
        for label_text, value in details:

            field = tk.Frame(
                card,
                bg=CARD_BG
            )

            field.pack(
                fill="x",
                pady=5
            )

            tk.Label(
                field,
                text=label_text,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=("Arial", 9)
            ).pack(anchor="w")

            tk.Label(
                field,
                text=str(value),
                bg=CARD_BG,
                fg=SIDEBAR_BG,
                font=("Arial", 10, "bold"),
                wraplength=420,
                justify="left"
            ).pack(
                anchor="w",
                pady=(3, 0)
            )

        # Display equipment status
        status_frame = tk.Frame(
            card,
            bg=CARD_BG
        )

        status_frame.pack(
            fill="x",
            pady=(12, 5)
        )

        tk.Label(
            status_frame,
            text="Current Status",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 9)
        ).pack(anchor="w")

        create_status_badge(
            status_frame,
            equipment.status
        ).pack(
            anchor="w",
            pady=5
        )

        # Create close button
        create_secondary_button(
            card,
            "Close",
            window.destroy
        ).pack(
            anchor="e",
            pady=(10, 0)
        )

    def on_view_motion(self, event):

        # Check whether the mouse is over the Actions column
        over_actions = (
            self.equipment_table.identify_region(event.x, event.y) == "cell"
            and self.equipment_table.identify_column(event.x) == "#6"
        )

        self.equipment_table.configure(
            cursor="hand2" if over_actions else ""
        )

        
    def build_details_section(self):

        # Create equipment details card
        self.details_card = create_card(
            self.main_frame,
            padding=16
        )

        self.details_card.pack(
            fill="x",
            padx=24,
            pady=(5, 20)
        )

        # Create section title
        tk.Label(
            self.details_card,
            text="Equipment Details",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        # Create details container
        self.details_grid = tk.Frame(
            self.details_card,
            bg=CARD_BG
        )

        self.details_grid.pack(
            fill="x"
        )

        # Configure grid columns
        for column in range(3):
            self.details_grid.grid_columnconfigure(
                column,
                weight=1
            )

        # Define equipment details
        details = [
            ("Equipment Name", "name"),
            ("Category", "category_name"),
            ("Serial Number", "serial_number"),
            ("Location", "location"),
            ("Description", "description")
        ]

        self.detail_labels = {}

        # Create detail fields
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
                text="Select an equipment",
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

        # Create status field
        status_frame = tk.Frame(
            self.details_grid,
            bg=CARD_BG
        )

        status_frame.grid(
            row=1,
            column=2,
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
        
        # Create equipment action buttons
        if self.is_admin:

            self.actions_frame = tk.Frame(
                self.details_card,
                bg=CARD_BG
            )

            self.actions_frame.pack(
                fill="x",
                pady=(15, 0)
            )

            # Create edit button
            self.edit_button = create_secondary_button(
                self.actions_frame,
                "Edit Equipment",
                self.open_edit_equipment
            )

            self.edit_button.pack(
                side="right",
                padx=5
            )

            # Create retire button
            self.retire_button = create_danger_button(
                self.actions_frame,
                "Retire Equipment",
                self.retire_selected_equipment
            )

            self.retire_button.pack(
                side="right",
                padx=5
            )

            # Disable buttons until equipment is selected
            self.edit_button.configure(
                state="disabled"
            )

            self.retire_button.configure(
                state="disabled"
            )
        # Initialize equipment details
        self.update_equipment_details(None)
    
    
    
    def update_equipment_details(self, equipment):

        # Clear previous status badge
        for widget in self.status_badge_container.winfo_children():
            widget.destroy()

        # Check whether an equipment is selected
        if equipment is None:

            for label in self.detail_labels.values():
                label.configure(
                    text="Select an equipment"
                )

            tk.Label(
                self.status_badge_container,
                text="Not selected",
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(anchor="w")

            return

        # Get equipment details
        values = {
            "name": equipment.name,
            "category_name": equipment.category_name or "Not specified",
            "serial_number": equipment.serial_number or "Not specified",
            "location": equipment.location or "Not specified",
            "description": equipment.description or "No description available"
        }

        # Update detail labels
        for key, value in values.items():

            self.detail_labels[key].configure(
                text=str(value)
            )

        # Display equipment status badge
        status_badge = create_status_badge(
            self.status_badge_container,
            equipment.status
        )

        status_badge.pack(anchor="w")


    
    def reset_filters(self):

        # Clear the search field
        self.search_entry.delete(0, "end")
        self.search_entry.insert(0, self.search_placeholder)
        self.search_entry.configure(foreground=TEXT_MUTED)

        # Reset category and status
        self.category_combo.current(0)
        self.status_combo.current(0)

        # Reload all equipment
        self.apply_filters("")
    
        
        
    def build_page(self):

        # Create the page header
        header = create_page_header(
            self.main_frame,
            "Equipment Management",
            "Manage laboratory equipment and availability."
        )

        header.pack(
            fill="x",
            padx=24,
            pady=(20, 15)
        )

        # Create the statistics container
        self.stats_frame = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.stats_frame.pack(
            fill="x",
            padx=18,
            pady=10
        )

        # Store statistics labels
        self.stat_labels = {}

        # Create statistics cards
        self.create_stat_card(
            self.stats_frame,
            "Total Equipment",
            "#3b6cf6"
        )

        self.create_stat_card(
            self.stats_frame,
            "Available",
            "#10b981"
        )

        self.create_stat_card(
            self.stats_frame,
            "Under Maintenance",
            "#f59e0b"
        )

        self.create_stat_card(
            self.stats_frame,
            "Retired",
            "#6b7280"
        )

        # Load statistics
        self.load_statistics()
        
        
        # Create the filters container
        self.filters_frame = tk.Frame(
            self.main_frame,
            bg=MAIN_BG
        )

        self.filters_frame.pack(
            fill="x",
            padx=24,
            pady=10
        )

        # Create the search bar
        self.search_placeholder = "Search equipment..."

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

        # Load equipment categories
        category_values = ["All Categories"]

        try:

            categories = self.equipment_service.get_all_categories()

            for category in categories:
                category_values.append(category.name)

        except Exception as error:

            messagebox.showerror(
                "Category Error",
                str(error),
                parent=self.main_frame
            )

        # Create category filter
        self.category_frame, self.category_combo = create_combobox(
            self.filters_frame,
            "Category",
            category_values,
            width=18
        )

        self.category_frame.pack(
            side="left",
            padx=5
        )

        self.category_combo.current(0)

        # Create status filter
        status_values = ["All Statuses"] + list(EQUIPMENT_STATUSES)

        self.status_frame, self.status_combo = create_combobox(
            self.filters_frame,
            "Status",
            status_values,
            width=18
        )

        self.status_frame.pack(
            side="left",
            padx=5
        )

        self.status_combo.current(0)

        # Create reset filters button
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
        
        # Create add equipment button for admins
        if self.is_admin:

            self.add_button = create_primary_button(
                self.filters_frame,
                "+ Add Equipment",
                self.open_add_equipment
            )

            self.add_button.pack(
                side="right",
                padx=(10, 0),
                pady=(17, 0)
            )

        # Handle filter selection
        self.category_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )

        self.status_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )
        
        
        # Create equipment list card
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

        # Create section title
        tk.Label(
            self.table_card,
            text="Equipment List",
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 14, "bold")
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        # Define table columns
        columns = (
            "equipment_id",
            "name",
            "category_name",
            "location",
            "status",
            "actions"
        )

        headings = (
            "",
            "Equipment",
            "Category",
            "Location",
            "Status",
            "Actions"
        )

        # Create equipment table
        self.table_frame, self.equipment_table = create_data_table(
            self.table_card,
            columns,
            headings=headings,
            height=10
        )

        self.table_frame.pack(
            fill="both",
            expand=True
        )

        # Hide equipment ID column
        self.equipment_table.column(
            "equipment_id",
            width=0,
            minwidth=0,
            stretch=False
        )

        # Configure column widths
        self.equipment_table.column("name", width=180, anchor="center")
        self.equipment_table.column("category_name", width=150, anchor="center")
        self.equipment_table.column("location", width=100, anchor="center")
        self.equipment_table.column("status", width=150, anchor="center")
        self.equipment_table.column("actions", width=80, anchor="center")
        self.equipment_table.heading("actions", anchor="center")

        # Apply status badges
        apply_status_badges(
            self.equipment_table,
            status_column="status"
        )

        # Handle equipment selection
        self.equipment_table.bind(
            "<<TreeviewSelect>>",
            self.on_equipment_select
        )
        
        # Handle View action click
        self.equipment_table.bind(
            "<ButtonRelease-1>",
            self.on_view_click
        )

        # Change cursor when hovering over View
        self.equipment_table.bind(
            "<Motion>",
            self.on_view_motion
        )

        # Create equipment details section
        self.build_details_section()

        # Display all equipment
        self.display_equipment(self.all_equipment)
        
        
    def create_stat_card(self, parent, title, accent_color):

        # Create the statistics card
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

        # Create the accent line
        accent = tk.Frame(
            card,
            bg=accent_color,
            height=4
        )

        accent.pack(
            fill="x",
            pady=(0, 12)
        )

        # Create the card title
        tk.Label(
            card,
            text=title,
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Arial", 10)
        ).pack(anchor="w")

        # Create the statistics value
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

        # Save the label reference
        self.stat_labels[title] = value_label


    def load_statistics(self):

        try:

            # Get all equipment
            equipment_list = self.equipment_service.get_all_equipment()
            
            self.all_equipment = equipment_list
            self.filtered_equipment = equipment_list
            
            # Count equipment statuses
            statistics = {
                "Total Equipment": len(equipment_list),

                "Available": sum(
                    1 for equipment in equipment_list
                    if equipment.status == "Available"
                ),

                "Under Maintenance": sum(
                    1 for equipment in equipment_list
                    if equipment.status == "Under Maintenance"
                ),

                "Retired": sum(
                    1 for equipment in equipment_list
                    if equipment.status == "Retired"
                )
            }

            # Update statistics cards
            for title, value in statistics.items():

                self.stat_labels[title].configure(
                    text=str(value)
                )

        except Exception as error:

            messagebox.showerror(
                "Equipment Error",
                str(error),
                parent=self.main_frame
            )