
import tkinter as tk
from tkinter import ttk

# استيراد ألوان المشروع من ملف Theme
from UI.theme import (
    SIDEBAR_BG,
    ACTIVE_BG,
    TEXT_LIGHT,
    TEXT_MUTED,
    MAIN_BG,
    CARD_BG,
    USER_BOX_BG,
)


# =========================================================
# A. BASIC LAYOUT - عناصر التخطيط الأساسية
# =========================================================

def create_card(parent, padding=16, background=CARD_BG, **kwargs):
    """إنشاء وإرجاع إطار يمكن استخدامه ككارت داخل الصفحات."""

    return tk.Frame(
        parent,
        bg=background,
        padx=padding,
        pady=padding,
        **kwargs
    )


def create_page_header(parent, title, subtitle=None):
    """إنشاء عنوان الصفحة مع وصف اختياري."""

    header = tk.Frame(parent, bg=MAIN_BG)

    title_label = tk.Label(
        header,
        text=title,
        bg=MAIN_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 20, "bold"),
        anchor="w"
    )
    title_label.pack(fill="x")

    if subtitle:
        subtitle_label = tk.Label(
            header,
            text=subtitle,
            bg=MAIN_BG,
            fg=TEXT_MUTED,
            font=("Arial", 10),
            anchor="w"
        )
        subtitle_label.pack(fill="x", pady=(5, 0))

    return header


# =========================================================
# B. BUTTONS - الأزرار المشتركة
# =========================================================

def _create_button(
    parent,
    text,
    command,
    background,
    foreground,
    **kwargs
):
    """إنشاء زر باستخدام الألوان والإعدادات المحددة."""

    button_options = {
        "text": text,
        "command": command,
        "bg": background,
        "fg": foreground,
        "activebackground": background,
        "activeforeground": foreground,
        "relief": "flat",
        "bd": 0,
        "padx": 14,
        "pady": 8,
        "cursor": "hand2",
        "font": ("Arial", 10)
    }

    button_options.update(kwargs)

    return tk.Button(parent, **button_options)


def create_primary_button(parent, text, command, **kwargs):
    """إنشاء زر أساسي للإجراءات الرئيسية."""

    return _create_button(
        parent,
        text,
        command,
        ACTIVE_BG,
        TEXT_LIGHT,
        **kwargs
    )


def create_secondary_button(parent, text, command, **kwargs):
    """إنشاء زر ثانوي للإجراءات العادية."""

    return _create_button(
        parent,
        text,
        command,
        USER_BOX_BG,
        TEXT_LIGHT,
        **kwargs
    )


def create_danger_button(parent, text, command, **kwargs):
    """إنشاء زر للإجراءات الحساسة مثل الحذف."""

    return _create_button(
        parent,
        text,
        command,
        SIDEBAR_BG,
        TEXT_LIGHT,
        **kwargs
    )


# =========================================================
# C. SEARCH - شريط البحث
# =========================================================

def create_search_bar(parent, placeholder, command=None):
    """
    إنشاء شريط بحث وإرجاع الإطار وخانة الإدخال.
    يتم إرسال النص المكتوب إلى الدالة command عند تنفيذ البحث.
    """

    search_frame = tk.Frame(parent, bg=MAIN_BG)

    search_entry = ttk.Entry(search_frame, width=30)
    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 8)
    )

    placeholder_text = placeholder

    search_entry.insert(0, placeholder_text)
    search_entry.configure(foreground=TEXT_MUTED)

    def on_focus_in(event):
        if search_entry.get() == placeholder_text:
            search_entry.delete(0, "end")
            search_entry.configure(foreground=SIDEBAR_BG)

    def on_focus_out(event):
        if not search_entry.get().strip():
            search_entry.insert(0, placeholder_text)
            search_entry.configure(foreground=TEXT_MUTED)

    def run_search(event=None):
        search_text = search_entry.get().strip()

        if search_text == placeholder_text:
            search_text = ""

        if command:
            command(search_text)

    search_entry.bind("<FocusIn>", on_focus_in)
    search_entry.bind("<FocusOut>", on_focus_out)
    search_entry.bind("<Return>", run_search)

    search_button = create_primary_button(
        search_frame,
        "Search",
        run_search
    )
    search_button.pack(side="right")

    return search_frame, search_entry


# =========================================================
# D. TABLES - الجداول
# =========================================================

def create_data_table(
    parent,
    columns,
    headings=None,
    height=10,
    show="headings"
):
    """
    إنشاء جدول باستخدام Treeview مع شريط تمرير رأسي.
    ترجع الدالة الإطار والجدول لاستخدامهما داخل الصفحة.
    """

    table_frame = tk.Frame(parent, bg=CARD_BG)

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show=show,
        height=height
    )

    for index, column in enumerate(columns):

        heading = column

        if headings and index < len(headings):
            heading = headings[index]

        tree.heading(column, text=heading)

        tree.column(
            column,
            width=120,
            minwidth=60,
            anchor="w",
            stretch=True
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    # الاحتفاظ بمرجع شريط التمرير
    tree._status_scrollbar = scrollbar

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    tree.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    return table_frame, tree


def populate_data_table(tree, rows):
    """حذف البيانات القديمة وإضافة الصفوف الجديدة."""

    # حذف الـ Badges القديمة إن وجدت
    if hasattr(tree, "_status_badges"):
        for badge in tree._status_badges.values():
            badge.destroy()

        tree._status_badges.clear()
        tree._status_badge_values.clear()

    for item in tree.get_children():
        tree.delete(item)

    for row in rows:
        tree.insert("", "end", values=row)

    # إعادة تحديث الـ Badges بعد إضافة البيانات
    if hasattr(tree, "_refresh_status_badges"):
        tree.after_idle(tree._refresh_status_badges)


def get_selected_row(tree):
    """إرجاع بيانات الصف المحدد أو None."""

    selected_items = tree.selection()

    if not selected_items:
        return None

    item = tree.item(selected_items[0])

    return item.get("values")


# =========================================================
# E. STATUS BADGES - مؤشرات الحالة
# =========================================================

def create_status_badge(parent, status):
    """إنشاء Badge ملونة حسب حالة الحجز أو الصيانة أو المعدات."""

    status_text = str(status).strip()
    normalized_status = status_text.lower().replace("_", " ")

    status_styles = {

        # Reservation statuses
        "pending": ("#FEF3C7", "#92400E"),
        "approved": ("#D1FAE5", "#065F46"),
        "rejected": ("#FEE2E2", "#991B1B"),
        "cancelled": ("#F3F4F6", "#374151"),
        "canceled": ("#F3F4F6", "#374151"),
        "completed": ("#DBEAFE", "#1E40AF"),

        # Maintenance statuses
        "open": ("#FEF3C7", "#92400E"),
        "in progress": ("#DBEAFE", "#1E40AF"),
        "closed": ("#D1FAE5", "#065F46"),

        # Equipment statuses
        "available": ("#D1FAE5", "#065F46"),
        "under maintenance": ("#FEF3C7", "#92400E"),
        "maintenance": ("#FEF3C7", "#92400E"),
        "retired": ("#F3F4F6", "#374151"),
        "unavailable": ("#FEE2E2", "#991B1B"),
        "active": ("#D1FAE5", "#065F46"),
    }

    background, foreground = status_styles.get(
        normalized_status,
        ("#F3F4F6", "#374151")
    )

    badge = tk.Label(
        parent,
        text=status_text,
        bg=background,
        fg=foreground,
        padx=10,
        pady=4,
        font=("Arial", 9, "bold"),
        relief="flat",
        bd=0
    )

    return badge


# =========================================================
# F. APPLY STATUS BADGES TO TREEVIEW
# =========================================================

def apply_status_badges(tree, status_column="status"):
    """
    عرض Badge واحدة داخل خلية الحالة في Treeview.

    يتم إخفاء النص الأصلي من الخلية بعد حفظه،
    وتحديث مكان الـ Badge عند التمرير أو تغيير حجم الجدول.
    """

    # التأكد من عدم تكرار التهيئة
    if hasattr(tree, "_status_badges"):
        return tree._refresh_status_badges

    tree._status_badges = {}
    tree._status_badge_values = {}

    # إعداد ارتفاع الصفوف
    style = ttk.Style(tree)

    style.configure(
        "LabShare.Treeview",
        rowheight=36
    )

    tree.configure(
        style="LabShare.Treeview"
    )

    # التأكد من وجود العمود المطلوب
    columns = list(tree["columns"])

    if status_column not in columns:
        raise ValueError(
            f"Column '{status_column}' does not exist."
        )

    def refresh_badges(event=None):
        """تحديث أماكن الـ Badges."""

        if not tree.winfo_exists():
            return

        for item_id in tree.get_children():

            # الحصول على الحالة المحفوظة
            status = tree._status_badge_values.get(item_id)

            # حفظ الحالة وإخفاء النص الأصلي أول مرة
            if status is None:

                status = tree.set(
                    item_id,
                    status_column
                )

                if not status:
                    continue

                tree._status_badge_values[item_id] = status

                # إخفاء النص الأصلي حتى لا يظهر مرتين
                tree.set(
                    item_id,
                    status_column,
                    ""
                )

            # تحديد مكان خلية الحالة
            cell_box = tree.bbox(
                item_id,
                status_column
            )

            badge = tree._status_badges.get(item_id)

            # إذا كان الصف خارج الجزء المرئي
            if not cell_box:

                if badge:
                    badge.place_forget()

                continue

            x, y, width, height = cell_box

            # إنشاء Badge إذا لم تكن موجودة
            if badge is None:

                badge = create_status_badge(
                    tree,
                    status
                )

                tree._status_badges[item_id] = badge

                # تحديد الصف عند الضغط على الـ Badge
                badge.bind(
                    "<Button-1>",
                    lambda event, row=item_id: (
                        tree.selection_set(row),
                        tree.focus(row)
                    )
                )

                # دعم التمرير باستخدام عجلة الماوس
                badge.bind(
                    "<MouseWheel>",
                    lambda event: tree.yview_scroll(
                        int(-event.delta / 120),
                        "units"
                    )
                )

            # حساب أبعاد الـ Badge
            badge.update_idletasks()

            badge_width = badge.winfo_reqwidth()
            badge_height = badge.winfo_reqheight()

            # التأكد من عدم تجاوز حدود الخلية
            badge_width = min(
                badge_width,
                max(1, width - 8)
            )

            badge_height = min(
                badge_height,
                height
            )

            # وضع الـ Badge في منتصف الخلية
            badge_x = x + (width - badge_width) // 2
            badge_y = y + (height - badge_height) // 2

            badge.place(
                x=badge_x,
                y=badge_y,
                width=badge_width,
                height=badge_height
            )

    # الاحتفاظ بالدالة لتحديث الـ Badges لاحقًا
    tree._refresh_status_badges = refresh_badges

    def schedule_refresh(event=None):
        tree.after_idle(refresh_badges)

    # تحديث عند تغيير الحجم
    tree.bind(
        "<Configure>",
        schedule_refresh,
        add="+"
    )

    # تحديث عند التمرير
    tree.bind(
        "<MouseWheel>",
        schedule_refresh,
        add="+"
    )

    tree.bind(
        "<Button-4>",
        schedule_refresh,
        add="+"
    )

    tree.bind(
        "<Button-5>",
        schedule_refresh,
        add="+"
    )

    # تحديث عند ظهور الجدول
    tree.bind(
        "<Expose>",
        schedule_refresh,
        add="+"
    )

    # ربط شريط التمرير بتحديث أماكن الـ Badges
    scrollbar = getattr(
        tree,
        "_status_scrollbar",
        None
    )

    if scrollbar:

        def scroll_and_refresh(*args):

            tree.yview(*args)

            schedule_refresh()

        scrollbar.configure(
            command=scroll_and_refresh
        )

    # تحديث أولي بعد ظهور الجدول
    tree.after_idle(refresh_badges)

    return refresh_badges


# =========================================================
# G. BASIC FORM FIELDS - حقول الإدخال الأساسية
# =========================================================

def create_form_field(parent, label, widget):
    """إنشاء إطار يحتوي على عنوان وحقل إدخال موجود بالفعل."""

    field_frame = tk.Frame(
        parent,
        bg=CARD_BG
    )

    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )

    field_label.pack(
        fill="x",
        pady=(0, 5)
    )

    widget.pack(fill="x")

    return field_frame


def create_text_input(
    parent,
    label,
    placeholder="",
    width=30
):
    """إنشاء خانة إدخال نصية مع عنوان ونص مؤقت اختياري."""

    field_frame = tk.Frame(
        parent,
        bg=CARD_BG
    )

    entry = ttk.Entry(
        field_frame,
        width=width
    )

    if placeholder:

        entry.insert(0, placeholder)

        entry.configure(
            foreground=TEXT_MUTED
        )

        def on_focus_in(event):

            if entry.get() == placeholder:

                entry.delete(0, "end")

                entry.configure(
                    foreground=SIDEBAR_BG
                )

        def on_focus_out(event):

            if not entry.get().strip():

                entry.insert(0, placeholder)

                entry.configure(
                    foreground=TEXT_MUTED
                )

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )

    field_label.pack(
        fill="x",
        pady=(0, 5)
    )

    entry.pack(fill="x")

    return field_frame, entry


def create_combobox(
    parent,
    label,
    values,
    state="readonly",
    width=30
):
    """إنشاء قائمة اختيار مع عنوان."""

    field_frame = tk.Frame(
        parent,
        bg=CARD_BG
    )

    combobox = ttk.Combobox(
        field_frame,
        values=values,
        state=state,
        width=width
    )

    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )

    field_label.pack(
        fill="x",
        pady=(0, 5)
    )

    combobox.pack(fill="x")

    return field_frame, combobox
