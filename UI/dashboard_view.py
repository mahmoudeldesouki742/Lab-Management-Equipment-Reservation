"""
Dashboard View
==============

Main dashboard of the LabShare system.

Shows a different layout depending on the user's role:
    - Admin Dashboard
    - Researcher Dashboard
"""

from __future__ import annotations

import tkinter as tk
from collections import Counter
from tkinter import messagebox, ttk
from typing import Any, Callable, Iterable, Optional, Sequence

from UI.components import (
    apply_status_badges,
    create_card,
    create_data_table,
    create_page_header,
    create_primary_button,
    create_secondary_button,
)
from UI.theme import ACTIVE_BG, CARD_BG, MAIN_BG, SIDEBAR_BG, TEXT_MUTED


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PAGE_PADX = 24
LARGE_TABLE_ROWS = 7   # visible rows before the table starts scrolling
SMALL_TABLE_ROWS = 5

BORDER_COLOR = "#e5e7eb"
COLOR_TEAL = "#14B8A6"
COLOR_AMBER = "#E59B32"
COLOR_RED = "#DC5B5B"
COLOR_PURPLE = "#8B6CE8"


class EquipmentStatus:
    AVAILABLE = "Available"
    UNDER_MAINTENANCE = "Under Maintenance"
    RETIRED = "Retired"


class ReservationStatus:
    PENDING = "Pending"
    APPROVED = "Approved"
    COMPLETED = "Completed"


# A column is a (key, heading) pair. The key must match the attribute
# name on the model object so rows can be built with getattr().
Column = tuple[str, str]

# A stat card is (title, value, description, accent_color).
StatCard = tuple[str, int, str, str]

# A quick action is (label, target_page, is_primary).
QuickAction = tuple[str, str, bool]


# ---------------------------------------------------------------------------
# Mouse wheel helpers
# ---------------------------------------------------------------------------

def _wheel_direction(event: tk.Event) -> int:
    """Return -1 (up) or 1 (down) for Windows / macOS / Linux wheel events."""
    if getattr(event, "num", None) == 4:
        return -1
    if getattr(event, "num", None) == 5:
        return 1
    return -1 if event.delta > 0 else 1


def _is_descendant(widget: Optional[tk.Misc], ancestor: tk.Misc) -> bool:
    """True if `widget` is `ancestor` or lives somewhere inside it."""
    while widget is not None:
        if widget == ancestor:
            return True
        widget = widget.master
    return False


_WHEEL_EVENTS = ("<MouseWheel>", "<Button-4>", "<Button-5>")


# ---------------------------------------------------------------------------
# View
# ---------------------------------------------------------------------------

class DashboardView:
    """Role-based dashboard (Admin / Researcher)."""

    def __init__(
        self,
        parent: tk.Widget,
        current_user: Any,
        equipment_service: Any,
        reservation_service: Any,
        maintenance_service: Any,
        on_navigate: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.parent = parent
        self.current_user = current_user

        self.equipment_service = equipment_service
        self.reservation_service = reservation_service
        self.maintenance_service = maintenance_service

        self.on_navigate = on_navigate
        self.is_admin: bool = self.current_user.is_admin()

        self.main_frame = tk.Frame(self.parent, bg=MAIN_BG)
        self.main_frame.pack(fill="both", expand=True)

        if self.is_admin:
            self.build_admin_dashboard()
        else:
            self.build_researcher_dashboard()

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def clear_frame(self) -> None:
        """Remove everything from the page."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_error(self, error: Exception) -> None:
        """Show an error message to the user."""
        messagebox.showerror("LabShare", str(error), parent=self.main_frame)

    def navigate(self, page: str) -> None:
        """Ask the App to switch to another page."""
        if self.on_navigate:
            self.on_navigate(page)

    # ------------------------------------------------------------------
    # Reusable UI builders
    # ------------------------------------------------------------------

    def _create_scrollable_area(self) -> tk.Frame:
        """Create a vertically scrollable area and return its content frame."""
        container = tk.Frame(self.main_frame, bg=MAIN_BG)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, bg=MAIN_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=MAIN_BG)

        content.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        # Anchored to the top-left corner and stretched to the canvas width.
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window_id, width=event.width),
        )

        canvas.configure(yscrollcommand=scrollbar.set, yscrollincrement=20)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._bind_page_mousewheel(canvas)

        return content

    @staticmethod
    def _bind_page_mousewheel(canvas: tk.Canvas) -> None:
        """Scroll the page with the mouse wheel while the pointer is over it."""

        def on_wheel(event: tk.Event) -> None:
            if not canvas.winfo_exists():
                return  # page was rebuilt / destroyed
            target = canvas.winfo_containing(event.x_root, event.y_root)
            if not _is_descendant(target, canvas):
                return
            if canvas.yview() == (0.0, 1.0):
                return  # everything already fits, nothing to scroll
            canvas.yview_scroll(3 * _wheel_direction(event), "units")

        for sequence in _WHEEL_EVENTS:
            canvas.bind_all(sequence, on_wheel, add="+")

    def _begin_page(self, title: str, subtitle: str) -> tk.Frame:
        """Clear the page, create the scroll area and add the header."""
        self.clear_frame()
        content = self._create_scrollable_area()

        header = create_page_header(content, title, subtitle)
        header.pack(fill="x", padx=PAGE_PADX, pady=(20, 10))

        return content

    def _create_stat_card(
        self,
        parent: tk.Widget,
        title: str,
        value: int,
        description: str,
        accent_color: str,
    ) -> tk.Widget:
        """Create a single statistics card."""
        card = create_card(parent, padding=18, background=CARD_BG)
        card.configure(highlightthickness=1, highlightbackground=BORDER_COLOR)

        tk.Label(
            card, text=title, bg=CARD_BG, fg=TEXT_MUTED, font=("Arial", 10)
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(value),
            bg=CARD_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 25, "bold"),
        ).pack(anchor="w", pady=(10, 5))

        tk.Label(
            card, text=description, bg=CARD_BG, fg=TEXT_MUTED, font=("Arial", 9)
        ).pack(anchor="w")

        tk.Frame(card, bg=accent_color, height=4).pack(
            fill="x", side="bottom", pady=(12, 0)
        )

        return card

    def _build_stat_cards(
        self, parent: tk.Widget, cards: Sequence[StatCard]
    ) -> None:
        """Lay out statistics cards in a single equal-width row."""
        frame = tk.Frame(parent, bg=MAIN_BG)
        frame.pack(fill="x", padx=PAGE_PADX, pady=10)

        for index, (title, value, description, color) in enumerate(cards):
            card = self._create_stat_card(frame, title, value, description, color)
            card.grid(row=0, column=index, padx=6, sticky="nsew")
            frame.grid_columnconfigure(index, weight=1)

    def _create_section_title(self, parent: tk.Widget, title: str) -> None:
        tk.Label(
            parent,
            text=title,
            bg=MAIN_BG,
            fg=SIDEBAR_BG,
            font=("Arial", 14, "bold"),
        ).pack(anchor="w", pady=(18, 10))

    def _build_table_section(
        self,
        parent: tk.Widget,
        title: str,
        columns: Sequence[Column],
        items: Iterable[Any],
        height: int,
    ) -> None:
        """Create a titled card containing a data table with status badges."""
        self._create_section_title(parent, title)

        card = create_card(parent, padding=12)
        card.pack(fill="x", padx=PAGE_PADX)

        keys = tuple(key for key, _ in columns)
        headings = tuple(heading for _, heading in columns)

        table_frame, tree = create_data_table(
            card, keys, headings=headings, height=height
        )
        table_frame.pack(fill="x", expand=True)

        for key in keys:
            tree.column(key, anchor="center")
            tree.heading(key, anchor="center")

        self._enable_vertical_scroll(tree)

        for item in items:
            tree.insert(
                "", "end", values=tuple(getattr(item, key) for key in keys)
            )

        # Badges must be applied after the rows are inserted.
        apply_status_badges(tree, status_column="status")

    @staticmethod
    def _enable_vertical_scroll(tree: ttk.Treeview) -> None:
        """Give a table a vertical scrollbar and cooperative mouse-wheel scrolling."""

        if not tree.cget("yscrollcommand"):
            scrollbar = ttk.Scrollbar(
                tree.master, orient="vertical", command=tree.yview
            )
            tree.configure(yscrollcommand=scrollbar.set)

            # Use the same geometry manager as the table to avoid Tk conflicts.
            if tree.winfo_manager() == "grid":
                info = tree.grid_info()
                scrollbar.grid(
                    row=info["row"], column=int(info["column"]) + 1, sticky="ns"
                )
            else:
                scrollbar.pack(side="right", fill="y", before=tree)

        def on_wheel(event: tk.Event) -> Optional[str]:
            if tree.yview() == (0.0, 1.0):
                return None  # table fits all rows -> let the page scroll
            tree.yview_scroll(2 * _wheel_direction(event), "units")
            return "break"  # table handled it, don't also scroll the page

        for sequence in _WHEEL_EVENTS:
            tree.bind(sequence, on_wheel)

    def _build_actions(
        self, parent: tk.Widget, actions: Sequence[QuickAction]
    ) -> None:
        """Create the quick navigation buttons row."""
        frame = tk.Frame(parent, bg=MAIN_BG)
        frame.pack(fill="x", padx=PAGE_PADX, pady=(20, 25))

        for label, page, is_primary in actions:
            factory = create_primary_button if is_primary else create_secondary_button
            factory(frame, label, lambda p=page: self.navigate(p)).pack(
                side="left", padx=5
            )

    @staticmethod
    def _recent(reservations: Iterable[Any], limit: Optional[int] = None) -> list[Any]:
        """Return reservations sorted newest first (optionally limited)."""
        return sorted(
            reservations, key=lambda item: item.reservation_id, reverse=True
        )[:limit]

    # ------------------------------------------------------------------
    # Admin dashboard
    # ------------------------------------------------------------------

    def build_admin_dashboard(self) -> None:
        """Build the Admin dashboard."""
        content = self._begin_page(
            "Admin Dashboard",
            "Overview of laboratory equipment, reservations and maintenance.",
        )

        try:
            equipment = self.equipment_service.get_all_equipment()
            maintenance = self.maintenance_service.get_all_maintenance()
            reservations = self.reservation_service.get_all_reservations()
        except Exception as error:
            self.show_error(error)
            return

        equipment_counts = Counter(item.status for item in equipment)
        reservation_counts = Counter(item.status for item in reservations)

        self._build_stat_cards(
            content,
            [
                ("Total Equipment", len(equipment), "Registered equipment", ACTIVE_BG),
                (
                    "Available Equipment",
                    equipment_counts[EquipmentStatus.AVAILABLE],
                    "Ready for reservation",
                    COLOR_TEAL,
                ),
                (
                    "Under Maintenance",
                    equipment_counts[EquipmentStatus.UNDER_MAINTENANCE],
                    "Currently being maintained",
                    COLOR_AMBER,
                ),
                (
                    "Retired Equipment",
                    equipment_counts[EquipmentStatus.RETIRED],
                    "Retired equipment",
                    COLOR_RED,
                ),
                (
                    "Pending Reservations",
                    reservation_counts[ReservationStatus.PENDING],
                    "Waiting for approval",
                    COLOR_PURPLE,
                ),
            ],
        )

        self._build_table_section(
            content,
            "Recent Reservations",
            columns=[
                ("reservation_id", "Reservation ID"),
                ("user_id", "Researcher ID"),
                ("equipment_id", "Equipment ID"),
                ("start_time", "Start Time"),
                ("end_time", "End Time"),
                ("status", "Status"),
            ],
            items=self._recent(reservations),
            height=LARGE_TABLE_ROWS,
        )

        self._build_table_section(
            content,
            "Maintenance Overview",
            columns=[
                ("maintenance_id", "Maintenance ID"),
                ("equipment_id", "Equipment ID"),
                ("description", "Description"),
                ("status", "Status"),
                ("reported_at", "Reported At"),
            ],
            items=maintenance,
            height=SMALL_TABLE_ROWS,
        )

        self._build_actions(
            content,
            [
                ("Manage Equipment", "equipment", True),
                ("View Reservations", "reservations", False),
                ("View Maintenance", "maintenance", False),
            ],
        )

    # ------------------------------------------------------------------
    # Researcher dashboard
    # ------------------------------------------------------------------

    def build_researcher_dashboard(self) -> None:
        """Build the Researcher dashboard."""
        content = self._begin_page(
            "My Dashboard",
            f"Welcome, {self.current_user.full_name}. "
            "Manage your laboratory reservations.",
        )

        try:
            equipment = self.equipment_service.get_all_equipment()
            reservations = self.reservation_service.get_user_reservations(
                self.current_user.user_id
            )
        except Exception as error:
            self.show_error(error)
            return

        equipment_counts = Counter(item.status for item in equipment)
        reservation_counts = Counter(item.status for item in reservations)

        self._build_stat_cards(
            content,
            [
                ("My Reservations", len(reservations), "All your reservations", ACTIVE_BG),
                (
                    "Pending",
                    reservation_counts[ReservationStatus.PENDING],
                    "Waiting for approval",
                    COLOR_AMBER,
                ),
                (
                    "Approved",
                    reservation_counts[ReservationStatus.APPROVED],
                    "Approved reservations",
                    COLOR_TEAL,
                ),
                (
                    "Completed",
                    reservation_counts[ReservationStatus.COMPLETED],
                    "Completed reservations",
                    COLOR_PURPLE,
                ),
                (
                    "Available Equipment",
                    equipment_counts[EquipmentStatus.AVAILABLE],
                    "Available equipment items",
                    ACTIVE_BG,
                ),
            ],
        )

        self._build_table_section(
            content,
            "My Recent Reservations",
            columns=[
                ("reservation_id", "Reservation ID"),
                ("equipment_id", "Equipment ID"),
                ("start_time", "Start Time"),
                ("end_time", "End Time"),
                ("status", "Status"),
            ],
            items=self._recent(reservations),
            height=LARGE_TABLE_ROWS,
        )

        available_items = [
            item for item in equipment if item.status == EquipmentStatus.AVAILABLE
        ]

        self._build_table_section(
            content,
            "Available Equipment",
            columns=[
                ("equipment_id", "Equipment ID"),
                ("name", "Equipment Name"),
                ("status", "Status"),
            ],
            items=available_items,
            height=SMALL_TABLE_ROWS,
        )

        self._build_actions(
            content,
            [
                ("Browse Equipment", "equipment", True),
                ("My Reservations", "reservations", False),
            ],
        )