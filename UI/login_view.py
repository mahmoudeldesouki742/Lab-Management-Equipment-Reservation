"""
Login View
----------
شاشة تسجيل الدخول في LabShare، مربوطة بـ AuthService.

طريقة العمل:
1. المستخدم يكتب اسمه وكلمة السر ويضغط Sign In.
2. نسأل AuthService هل البيانات صحيحة.
3. لو صحيحة نستدعي on_success(user) (دي دالة جاية من Main.py)
   وبعدها Main.py يغلق النافذة ويفتح التطبيق الرئيسي.
"""

import tkinter as tk
from tkinter import ttk, messagebox

# الألوان والخطوط من ملف الثيم (عشان الشكل يبقى موحد مع باقي التطبيق)
from UI.theme import (
    SIDEBAR_BG,
    ACTIVE_BG,
    TEXT_LIGHT,
    TEXT_MUTED,
    MAIN_BG,
    CARD_BG,
    SKELETON,
    FONT_SMALL,
    FONT_NORMAL,
    FONT_SUBTITLE,
    FONT_FAMILY,
)

# مكونات جاهزة من ملف الكومبوننتس (أزرار + خانة إدخال بعنوان)
from UI.components import (
    create_primary_button,
    create_secondary_button,
    create_text_input,
)

# أنواع الأخطاء اللي AuthService بيرفعها
from logic.exceptions import AuthenticationError, ValidationError

# =========================================================
# Constants - ثوابت الشاشة
# =========================================================

BORDER = "#e5e7eb"       # لون حدود الكارت
ERROR_BG = "#FEE2E2"     # خلفية صندوق رسالة الخطأ (أحمر فاتح)
ERROR_FG = "#991B1B"     # لون نص رسالة الخطأ (أحمر غامق)

# أسماء التبويبين اللي بتظهر في الشاشة
ROLE_RESEARCHER = "Researcher"
ROLE_ADMIN = "Administrator"

# الدور اللي بيتسجل بيه أي حساب جديد من شاشة الدخول.
# ثابت على Researcher عشان محدش يعمل نفسه Admin.
# لو اسم الدور في Config.ROLES مختلف عدّله هنا.
SELF_REGISTER_ROLE = "Researcher"


def _center(window, width, height):
    """توسيط النافذة في منتصف الشاشة بالحجم المطلوب."""

    x = (window.winfo_screenwidth() - width) // 2
    y = (window.winfo_screenheight() - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")


class LoginView:
    """نافذة تسجيل الدخول."""

    def __init__(self, auth_service, on_success):
        # auth_service: الكائن المسؤول عن التحقق من الباسورد في الداتا بيز
        self.auth_service = auth_service

        # on_success: دالة بتتنادى بعد الدخول الناجح ومعاها المستخدم
        self.on_success = on_success

        # التبويب المختار حاليًا (الافتراضي Researcher)
        self.selected_role = ROLE_RESEARCHER

        # إنشاء النافذة نفسها
        self.root = tk.Tk()
        self.root.title("Lab Mangement - Login")
        self.root.configure(bg=MAIN_BG)
        self.root.resizable(False, False)      # منع تغيير الحجم
        _center(self.root, 420, 560)

        # بناء كل عناصر الشاشة
        self._build()

        # المؤشر يبدأ في خانة اسم المستخدم
        self.username_entry.focus_set()

        # الضغط على Enter = نفس الضغط على زر Sign In
        self.root.bind("<Return>", lambda event: self.sign_in())

    def run(self):
        """تشغيل النافذة (بتفضل مفتوحة لحد ما تتقفل)."""

        self.root.mainloop()

    # =====================================================
    # UI - بناء الشاشة
    # =====================================================

    def _build(self):
        # الكارت الأبيض اللي فيه كل العناصر
        card = tk.Frame(
            self.root, bg=CARD_BG,
            highlightthickness=1, highlightbackground=BORDER
        )
        card.pack(fill="both", expand=True, padx=24, pady=24)

        # إطار داخلي لإضافة مسافات من الأطراف
        inner = tk.Frame(card, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=26, pady=24)

        # ---------- الهيدر: اللوجو + اسم البرنامج ----------
        header = tk.Frame(inner, bg=CARD_BG)
        header.pack(fill="x", pady=(0, 20))

        # مربع اللوجو
        tk.Label(
            header, text="LAB", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
            font=(FONT_FAMILY, 10, "bold"), width=5, height=2
        ).pack(side="left", padx=(0, 12))

        titles = tk.Frame(header, bg=CARD_BG)
        titles.pack(side="left")

        tk.Label(
            titles, text="Lab Mangement", bg=CARD_BG,
            fg=SIDEBAR_BG, font=FONT_SUBTITLE
        ).pack(anchor="w")

        tk.Label(
            titles, text="Laboratory Management System",
            bg=CARD_BG, fg=TEXT_MUTED, font=FONT_SMALL
        ).pack(anchor="w")

        # ---------- تبويبات الدور (Researcher / Administrator) ----------
        tabs = tk.Frame(inner, bg=CARD_BG)
        tabs.pack(fill="x", pady=(0, 16))

        # قاموس بنحفظ فيه الزرين عشان نغيّر لونهم لما نختار تبويب
        self.tab_buttons = {}

        for role in (ROLE_RESEARCHER, ROLE_ADMIN):
            button = tk.Button(
                tabs, text=role, relief="flat", bd=0,
                font=FONT_NORMAL, cursor="hand2", pady=8,
                command=lambda r=role: self._select_role(r)
            )
            button.pack(side="left", fill="x", expand=True)
            self.tab_buttons[role] = button

        # تلوين التبويب الافتراضي كأنه مختار
        self._select_role(ROLE_RESEARCHER)

        # ---------- صندوق رسالة الخطأ ----------
        # بنعمله هنا بس من غير pack، فيفضل مخفي لحد ما يحصل خطأ
        self.error_label = tk.Label(
            inner, text="", bg=ERROR_BG, fg=ERROR_FG,
            font=FONT_SMALL, wraplength=320, justify="left",
            anchor="w", padx=10, pady=8
        )

        # ---------- خانة اسم المستخدم ----------
        self.username_frame, self.username_entry = create_text_input(
            inner, "Username"
        )
        self.username_frame.pack(fill="x", pady=(0, 14))

        # ---------- خانة كلمة السر ----------
        self.password_frame = tk.Frame(inner, bg=CARD_BG)
        self.password_frame.pack(fill="x", pady=(0, 20))

        tk.Label(
            self.password_frame, text="Password", bg=CARD_BG,
            fg=SIDEBAR_BG, font=FONT_NORMAL, anchor="w"
        ).pack(fill="x", pady=(0, 5))

        password_row = tk.Frame(self.password_frame, bg=CARD_BG)
        password_row.pack(fill="x")

        # show="•" يخلي الحروف تظهر نقط بدل النص الحقيقي
        self.password_entry = ttk.Entry(password_row, show="•")
        self.password_entry.pack(side="left", fill="x", expand=True)

        # زر إظهار/إخفاء كلمة السر
        self.toggle_button = tk.Button(
            password_row, text="Show", relief="flat", bd=0,
            bg=SKELETON, fg=SIDEBAR_BG, font=FONT_SMALL,
            cursor="hand2", padx=10, command=self._toggle_password
        )
        self.toggle_button.pack(side="left", padx=(6, 0), fill="y")

        # ---------- زر تسجيل الدخول ----------
        create_primary_button(
            inner, "Sign In", self.sign_in
        ).pack(fill="x", ipady=4)

        # ---------- رابط طلب حساب جديد ----------
        link = tk.Label(
            inner, text="Request Laboratory Account",
            bg=CARD_BG, fg=ACTIVE_BG, font=FONT_SMALL, cursor="hand2"
        )
        link.pack(pady=(18, 0))
        link.bind("<Button-1>", lambda event: self.open_register())

    def _select_role(self, role):
        """تغيير التبويب المختار وتلوينه (الأزرق = المختار)."""

        self.selected_role = role

        for name, button in self.tab_buttons.items():
            active = name == role
            button.configure(
                bg=ACTIVE_BG if active else SKELETON,
                fg=TEXT_LIGHT if active else SIDEBAR_BG,
                activebackground=ACTIVE_BG if active else SKELETON,
                activeforeground=TEXT_LIGHT if active else SIDEBAR_BG,
            )

    def _toggle_password(self):
        """إظهار كلمة السر لو مخفية، وإخفاؤها لو ظاهرة."""

        hidden = self.password_entry.cget("show") != ""
        self.password_entry.configure(show="" if hidden else "•")
        self.toggle_button.configure(text="Hide" if hidden else "Show")

    def _show_error(self, message):
        """إظهار صندوق الخطأ الأحمر فوق خانة اسم المستخدم."""

        self.error_label.configure(text=message)
        self.error_label.pack(
            fill="x", pady=(0, 14), before=self.username_frame
        )

    def _hide_error(self):
        """إخفاء صندوق الخطأ."""

        self.error_label.pack_forget()

    # =====================================================
    # Sign in - تسجيل الدخول
    # =====================================================

    def sign_in(self):
        """التحقق من البيانات وفتح التطبيق لو صحيحة."""

        # نخفي أي خطأ قديم قبل المحاولة الجديدة
        self._hide_error()

        # strip() بتشيل المسافات الزيادة من اسم المستخدم
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        try:
            # AuthService بيتحقق من الباسورد وبيرجع كائن User لو صحيح
            user = self.auth_service.login(username, password)

        except (AuthenticationError, ValidationError) as exc:
            # بيانات غلط أو حقل فاضي: نعرض الرسالة الجاية من الـ Service
            self._show_error(str(exc))
            return

        except Exception as exc:
            # أي خطأ غير متوقع (مثلًا مشكلة في الداتا بيز)
            self._show_error(f"Unexpected error: {exc}")
            return

        # التأكد إن التبويب المختار يطابق دور الحساب الحقيقي
        wants_admin = self.selected_role == ROLE_ADMIN

        if wants_admin and not user.is_admin():
            self._show_error(
                "This account does not have Administrator access. "
                "Please use the Researcher tab."
            )
            return

        if not wants_admin and user.is_admin():
            self._show_error(
                "This is an Administrator account. "
                "Please use the Administrator tab."
            )
            return

        # كل حاجة تمام: نبلّغ Main.py بالمستخدم عشان يفتح التطبيق
        self.on_success(user)

    # =====================================================
    # Register dialog - نافذة إنشاء حساب جديد
    # =====================================================

    def open_register(self):
        """فتح نافذة منبثقة لتسجيل حساب جديد."""

        win = tk.Toplevel(self.root)
        win.title("Request Laboratory Account")
        win.configure(bg=MAIN_BG)
        win.resizable(False, False)
        win.transient(self.root)       # تفضل فوق نافذة الدخول
        _center(win, 400, 520)
        win.grab_set()                 # تمنع الضغط على نافذة الدخول لحد ما تتقفل

        card = tk.Frame(
            win, bg=CARD_BG,
            highlightthickness=1, highlightbackground=BORDER
        )
        card.pack(fill="both", expand=True, padx=20, pady=20)

        inner = tk.Frame(card, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=22, pady=20)

        tk.Label(
            inner, text="Create Account", bg=CARD_BG,
            fg=SIDEBAR_BG, font=FONT_SUBTITLE, anchor="w"
        ).pack(fill="x", pady=(0, 14))

        # قاموس بنحفظ فيه خانات الإدخال عشان نقرأ منها بعدين
        fields = {}

        for key, label, secret in (
            ("full_name", "Full Name", False),
            ("username", "Username", False),
            ("password", "Password", True),
            ("confirm", "Confirm Password", True),
        ):
            frame, entry = create_text_input(inner, label)
            frame.pack(fill="x", pady=(0, 10))

            # خانات الباسورد بتظهر نقط
            if secret:
                entry.configure(show="•")

            fields[key] = entry

        fields["full_name"].focus_set()

        def submit():
            """إرسال بيانات الحساب الجديد للـ AuthService."""

            # التأكد إن الباسوردين متطابقين
            if fields["password"].get() != fields["confirm"].get():
                messagebox.showerror(
                    "Password mismatch",
                    "The passwords do not match.",
                    parent=win
                )
                return

            try:
                self.auth_service.register({
                    "full_name": fields["full_name"].get(),
                    "username": fields["username"].get(),
                    "password": fields["password"].get(),
                    "role": SELF_REGISTER_ROLE,   # دايمًا Researcher
                })

            except Exception as exc:
                # مثلًا: اسم المستخدم موجود، أو الباسورد ضعيف
                messagebox.showerror(
                    "Could not create account", str(exc), parent=win
                )
                return

            username = fields["username"].get().strip()
            win.destroy()

            # نملأ خانة اسم المستخدم تلقائيًا في شاشة الدخول
            self.username_entry.delete(0, "end")
            self.username_entry.insert(0, username)
            self.password_entry.delete(0, "end")
            self.password_entry.focus_set()

            messagebox.showinfo(
                "Account created",
                "Your account was created. You can sign in now."
            )

        # أزرار النافذة (Create + Cancel)
        buttons = tk.Frame(inner, bg=CARD_BG)
        buttons.pack(side="bottom", fill="x")

        create_primary_button(
            buttons, "Create Account", submit
        ).pack(side="right")

        create_secondary_button(
            buttons, "Cancel", win.destroy
        ).pack(side="right", padx=(0, 8))

        