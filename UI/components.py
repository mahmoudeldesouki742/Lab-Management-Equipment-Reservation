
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
    SKELETON,
    USER_BOX_BG,
)


# =========================================================
# A. BASIC LAYOUT - عناصر التخطيط الأساسية
# =========================================================

def create_card(parent, padding=16, background=CARD_BG, **kwargs):
    """إنشاء وإرجاع إطار يمكن استخدامه ككارت داخل الصفحات."""

    card = tk.Frame(
        parent,
        bg=background,
        padx=padding,
        pady=padding,
        **kwargs
    )

    return card


def create_page_header(parent, title, subtitle=None):
    """إنشاء عنوان الصفحة مع وصف اختياري."""

    # الإطار الرئيسي الذي يحتوي على العنوان والوصف
    header = tk.Frame(parent, bg=MAIN_BG)

    # إنشاء العنوان الرئيسي
    title_label = tk.Label(
        header,
        text=title,
        bg=MAIN_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 20, "bold"),
        anchor="w"
    )
    title_label.pack(fill="x")

    # إنشاء الوصف فقط إذا تم تمريره للدالة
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

    # الإعدادات الافتراضية المشتركة بين جميع أنواع الأزرار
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

    # السماح لمستخدم الدالة بتعديل الإعدادات أو إضافة إعدادات أخرى
    button_options.update(kwargs)

    button = tk.Button(parent, **button_options)

    return button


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

    # الإطار الذي يحتوي على خانة البحث والزر
    search_frame = tk.Frame(parent, bg=MAIN_BG)

    # إنشاء خانة إدخال البحث
    search_entry = ttk.Entry(search_frame, width=30)
    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 8)
    )

    # حفظ النص الذي سيظهر كـ Placeholder
    placeholder_text = placeholder

    # وضع النص المؤقت داخل خانة البحث
    search_entry.insert(0, placeholder_text)
    search_entry.configure(foreground=TEXT_MUTED)

    # حذف النص المؤقت عند الضغط داخل خانة البحث
    def on_focus_in(event):
        if search_entry.get() == placeholder_text:
            search_entry.delete(0, "end")
            search_entry.configure(foreground=SIDEBAR_BG)

    # إعادة النص المؤقت إذا ترك المستخدم الخانة فارغة
    def on_focus_out(event):
        if not search_entry.get().strip():
            search_entry.insert(0, placeholder_text)
            search_entry.configure(foreground=TEXT_MUTED)

    # تنفيذ البحث وإرسال النص إلى الـ Callback
    def run_search(event=None):
        search_text = search_entry.get().strip()

        # التأكد من عدم إرسال النص المؤقت باعتباره كلمة بحث
        if search_text == placeholder_text:
            search_text = ""

        if command:
            command(search_text)

    # ربط الأحداث بخانة البحث
    search_entry.bind("<FocusIn>", on_focus_in)
    search_entry.bind("<FocusOut>", on_focus_out)
    search_entry.bind("<Return>", run_search)

    # إنشاء زر البحث وربطه بنفس دالة التنفيذ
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

    # الإطار الذي يحتوي على الجدول وشريط التمرير
    table_frame = tk.Frame(parent, bg=CARD_BG)

    # إنشاء الجدول وتحديد الأعمدة
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show=show,
        height=height
    )

    # إعداد أسماء الأعمدة وعرضها
    for index, column in enumerate(columns):
        heading = column

        # استخدام العناوين المخصصة إذا تم تمريرها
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

    # إنشاء شريط التمرير وربطه بالجدول
    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    # عرض الجدول وشريط التمرير داخل الإطار
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return table_frame, tree


def populate_data_table(tree, rows):
    """حذف البيانات القديمة وإضافة الصفوف الجديدة إلى الجدول."""

    # حذف جميع الصفوف الموجودة حاليًا
    for item in tree.get_children():
        tree.delete(item)

    # إضافة الصفوف الجديدة
    for row in rows:
        tree.insert("", "end", values=row)


def get_selected_row(tree):
    """إرجاع بيانات الصف المحدد أو None إذا لم يتم تحديد صف."""

    # الحصول على الصفوف التي اختارها المستخدم
    selected_items = tree.selection()

    # التأكد من وجود صف محدد
    if not selected_items:
        return None

    # الحصول على بيانات أول صف محدد
    item = tree.item(selected_items[0])

    return item.get("values")


# =========================================================
# E. STATUS BADGES - مؤشرات الحالة
# =========================================================

def create_status_badge(parent, status):
    """إنشاء Label يعرض حالة العنصر بلون مناسب."""

    # تحويل الحالة إلى نص وإزالة المسافات الزائدة
    status_text = str(status).strip()
    normalized_status = status_text.lower()

    # الحالات الإيجابية
    if normalized_status in (
        "available",
        "approved",
        "active"
    ):
        background = ACTIVE_BG
        foreground = TEXT_LIGHT

    # الحالات التي تحتاج إلى متابعة
    elif normalized_status in (
        "pending",
        "under maintenance",
        "maintenance"
    ):
        background = SKELETON
        foreground = SIDEBAR_BG

    # الحالات غير النشطة أو المرفوضة
    elif normalized_status in (
        "cancelled",
        "canceled",
        "rejected",
        "unavailable"
    ):
        background = SIDEBAR_BG
        foreground = TEXT_LIGHT

    # أي حالة أخرى غير موجودة في القوائم السابقة
    else:
        background = USER_BOX_BG
        foreground = TEXT_LIGHT

    # إنشاء مؤشر الحالة
    badge = tk.Label(
        parent,
        text=status_text,
        bg=background,
        fg=foreground,
        padx=10,
        pady=4,
        font=("Arial", 9, "bold")
    )

    return badge


# =========================================================
# F. BASIC FORM FIELDS - حقول الإدخال الأساسية
# =========================================================

def create_form_field(parent, label, widget):
    """إنشاء إطار يحتوي على عنوان وحقل إدخال موجود بالفعل."""

    # إنشاء الإطار الذي سيحتوي على العنوان والـ Widget
    field_frame = tk.Frame(parent, bg=CARD_BG)

    # إنشاء عنوان الحقل
    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )
    field_label.pack(fill="x", pady=(0, 5))

    # وضع الـ Widget داخل الإطار
    widget.pack(fill="x")

    return field_frame


def create_text_input(
    parent,
    label,
    placeholder="",
    width=30
):
    """إنشاء خانة إدخال نصية مع عنوان ونص مؤقت اختياري."""

    # إنشاء الإطار أولًا حتى يكون هو الـ Parent الصحيح لخانة الإدخال
    field_frame = tk.Frame(parent, bg=CARD_BG)

    # إنشاء خانة الإدخال داخل الإطار
    entry = ttk.Entry(field_frame, width=width)

    # إضافة النص المؤقت إذا تم توفيره
    if placeholder:
        entry.insert(0, placeholder)
        entry.configure(foreground=TEXT_MUTED)

        # حذف النص المؤقت عند الضغط داخل الخانة
        def on_focus_in(event):
            if entry.get() == placeholder:
                entry.delete(0, "end")
                entry.configure(foreground=SIDEBAR_BG)

        # إعادة النص المؤقت إذا كانت الخانة فارغة
        def on_focus_out(event):
            if not entry.get().strip():
                entry.insert(0, placeholder)
                entry.configure(foreground=TEXT_MUTED)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    # إنشاء عنوان الحقل
    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )
    field_label.pack(fill="x", pady=(0, 5))

    # عرض خانة الإدخال أسفل العنوان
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

    # إنشاء الإطار أولًا حتى يكون هو الـ Parent الصحيح للقائمة
    field_frame = tk.Frame(parent, bg=CARD_BG)

    # إنشاء القائمة داخل الإطار
    combobox = ttk.Combobox(
        field_frame,
        values=values,
        state=state,
        width=width
    )

    # إنشاء عنوان القائمة
    field_label = tk.Label(
        field_frame,
        text=label,
        bg=CARD_BG,
        fg=SIDEBAR_BG,
        font=("Arial", 10),
        anchor="w"
    )
    field_label.pack(fill="x", pady=(0, 5))

    # عرض القائمة أسفل العنوان
    combobox.pack(fill="x")

    return field_frame, combobox
