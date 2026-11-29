
import tkinter as tk

SIDEBAR_BG = "#111c2e"     # لون القائمة الجانبية (كحلي غامق)
ACTIVE_BG = "#3b6cf6"      # لون الزر النشط (أزرق)
TEXT_LIGHT = "#ffffff"     # أبيض
TEXT_MUTED = "#8a96a8"     # رمادي للنصوص العادية في القائمة
MAIN_BG = "#f6f7f9"        # لون خلفية الصفحة (رمادي فاتح جدا)
CARD_BG = "#ffffff"        # لون الكروت (أبيض)
SKELETON = "#f0f1f4"       # رمادي فاتح للمربعات الفاضية (شكل التحميل)
USER_BOX_BG = "#1b2638"    # لون صندوق المستخدم تحت

root = tk.Tk()
root.title("LabShare")
root.geometry("857x817")
root.configure(bg=MAIN_BG)

sidebar = tk.Frame(root, bg=SIDEBAR_BG, width=148)
sidebar.pack(side="left", fill="y")   
sidebar.pack_propagate(False)         # بنمنع القائمة إنها تصغر على حجم اللي جواها

# --- اسم البرنامج فوق ---
tk.Label(sidebar, text="LabShare", bg=SIDEBAR_BG, fg=TEXT_LIGHT,
         font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
# anchor="w" يعني نخلي النص ناحية الشمال (w = west)

tk.Label(sidebar, text="Equipment System v2.4", bg=SIDEBAR_BG, fg=TEXT_MUTED,
         font=("Arial", 7)).pack(anchor="w", padx=10, pady=(0, 18))


# --- دالة بتعمل لنا زر في القائمة (علشان منكررش الكود 5 مرات) ---
def make_menu_item(text, active=False, admin=False):
    # لو الزر نشط يبقى لونه أزرق، غير كده نفس لون القائمة
    if active:
        bg = ACTIVE_BG
        fg = TEXT_LIGHT
    else:
        bg = SIDEBAR_BG
        fg = TEXT_MUTED

    # الصف اللي هيشيل النص وكلمة ADMIN
    row = tk.Frame(sidebar, bg=bg, height=26)
    row.pack(fill="x", padx=5, pady=1)    # fill="x" يعني ياخد العرض كله
    row.pack_propagate(False)

    # نص الزر
    tk.Label(row, text="   " + text, bg=bg, fg=fg,
             font=("Arial", 8, "bold" if active else "normal")).pack(side="left")

    # لو الزر للأدمن بس، نضيف كلمة ADMIN على اليمين
    if admin:
        tk.Label(row, text="ADMIN", bg=bg, fg=TEXT_LIGHT,
                 font=("Arial", 6, "bold")).pack(side="right", padx=8)


# --- نعمل الأزرار الخمسة ---
make_menu_item("Dashboard", active=True)
make_menu_item("Equipment")
make_menu_item("Reservations")
make_menu_item("Maintenance", admin=True)
make_menu_item("Reports", admin=True)

# --- صندوق المستخدم في أسفل القائمة ---
user_box = tk.Frame(sidebar, bg=USER_BOX_BG, height=40)
user_box.pack(side="bottom", fill="x", padx=5, pady=8)   # side="bottom" يعني تحت
user_box.pack_propagate(False)

# دايرة/مربع الأحرف الأولى (SJ)
tk.Label(user_box, text="SJ", bg=ACTIVE_BG, fg=TEXT_LIGHT,
         font=("Arial", 8, "bold"), width=3, height=1).pack(side="left", padx=6)

# الاسم والوظيفة فوق بعض داخل Frame صغير
user_text = tk.Frame(user_box, bg=USER_BOX_BG)
user_text.pack(side="left")
tk.Label(user_text, text="Dr. Sarah Jenkins", bg=USER_BOX_BG, fg=TEXT_LIGHT,
         font=("Arial", 7, "bold")).pack(anchor="w")
tk.Label(user_text, text="Admin / Senior Res...", bg=USER_BOX_BG, fg=TEXT_MUTED,
         font=("Arial", 6)).pack(anchor="w")

# ------------------------------------------------------------
# 4) الجزء الرئيسي (على اليمين)
# ------------------------------------------------------------
main = tk.Frame(root, bg=MAIN_BG)
main.pack(side="left", fill="both", expand=True)   # expand=True يعني ياخد باقي المساحة

# --- الشريط الأبيض اللي فوق ---
top_bar = tk.Frame(main, bg=CARD_BG, height=44)
top_bar.pack(fill="x")

# --- الكارت العريض الأول (العنوان) ---
header_card = tk.Frame(main, bg=CARD_BG, height=48)
header_card.pack(fill="x", padx=16, pady=(8, 16))
header_card.pack_propagate(False)

# المربع الفاضي الأزرق الفاتح على الشمال
tk.Frame(header_card, bg="#e8eefc", width=26, height=26).pack(side="left", padx=10)

# --- صف الكروت الأربعة ---
cards_row = tk.Frame(main, bg=MAIN_BG)
cards_row.pack(fill="x", padx=16)

# نخلي الأعمدة الأربعة بنفس العرض
for col in range(4):
    cards_row.columnconfigure(col, weight=1, uniform="cards")

# حلقة for بتكرر نفس الكود 4 مرات علشان نعمل 4 كروت
for col in range(4):
    card = tk.Frame(cards_row, bg=CARD_BG, height=54)
    card.grid(row=0, column=col, sticky="ew", padx=6)   # grid بيرص العناصر في جدول
    card.pack_propagate(False)

    # الكارت الرابع في الصورة من غير مربع، فبنضيف المربع للتلاتة الأولانيين بس
    if col < 3:
        tk.Frame(card, bg=SKELETON, width=22, height=22).pack(side="left", padx=10)


root.mainloop()