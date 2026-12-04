import ctypes
import random
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

# ==========================================
# Neformalni AutoClicker Pro v1.0
# Автор: Neformalni (@neformalniUtilit)
# ==========================================

user32 = ctypes.windll.user32

# Коды виртуальных клавиш Windows
VK_CODES = {
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "X1 (Боковая 1)": 0x05,
    "X2 (Боковая 2)": 0x06,
    "CAPS LOCK": 0x14,
    "INSERT": 0x2D,
}

# Флаги событий мыши Windows API
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040


class NeformalniClickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Neformalni AutoClicker Pro")
        self.root.geometry("430x540")
        self.root.resizable(False, False)
        self.root.configure(bg="#121217")

        self.running = False
        self.click_count = 0
        self.hotkey_pressed_prev = False
        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)

        self._setup_styles()
        self._build_ui()

        self.worker_thread = threading.Thread(target=self._click_loop, daemon=True)
        self.worker_thread.start()

        self.hotkey_thread = threading.Thread(target=self._hotkey_listener, daemon=True)
        self.hotkey_thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground="#1E1E28",
            background="#2B2B38",
            foreground="#FFFFFF",
            arrowcolor="#00E676",
            borderwidth=0,
        )

    def _build_ui(self):
        bg_main = "#121217"
        bg_card = "#1B1B24"
        accent = "#00E676"
        text_main = "#FFFFFF"
        text_sub = "#9E9EB3"

        # Шапка
        header = tk.Frame(self.root, bg=bg_main)
        header.pack(fill="x", padx=20, pady=(16, 8))

        tk.Label(
            header,
            text="⚡ NEFORMALNI CLICKER",
            font=("Segoe UI", 16, "bold"),
            fg=accent,
            bg=bg_main,
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Умный игровой автокликер с рандомизацией | @neformalniUtilit",
            font=("Segoe UI", 9),
            fg=text_sub,
            bg=bg_main,
        ).pack(anchor="w", pady=(2, 0))

        # Блок 1: Скорость (CPS)
        card_speed = tk.Frame(self.root, bg=bg_card, padx=15, pady=12)
        card_speed.pack(fill="x", padx=20, pady=6)

        top_speed = tk.Frame(card_speed, bg=bg_card)
        top_speed.pack(fill="x")

        tk.Label(
            top_speed,
            text="Скорость кликов (CPS):",
            font=("Segoe UI", 10, "bold"),
            fg=text_main,
            bg=bg_card,
        ).pack(side="left")

        self.cps_label = tk.Label(
            top_speed,
            text="12 CPS",
            font=("Segoe UI", 11, "bold"),
            fg=accent,
            bg=bg_card,
        )
        self.cps_label.pack(side="right")

        self.cps_var = tk.IntVar(value=12)
        self.cps_slider = tk.Scale(
            card_speed,
            from_=1,
            to=60,
            orient="horizontal",
            variable=self.cps_var,
            command=self._update_cps_label,
            bg=bg_card,
            fg=text_main,
            troughcolor="#2A2A36",
            activebackground=accent,
            highlightthickness=0,
            showvalue=False,
        )
        self.cps_slider.pack(fill="x", pady=(8, 4))

        self.humanize_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            card_speed,
            text="Анти-детект (плавающий интервал ±25% как у живого игрока)",
            variable=self.humanize_var,
            font=("Segoe UI", 9),
            fg=text_sub,
            bg=bg_card,
            selectcolor="#121217",
            activebackground=bg_card,
            activeforeground=text_main,
        ).pack(anchor="w")

        # Блок 2: Кнопка мыши и режим работы
        card_mode = tk.Frame(self.root, bg=bg_card, padx=15, pady=12)
        card_mode.pack(fill="x", padx=20, pady=6)

        row1 = tk.Frame(card_mode, bg=bg_card)
        row1.pack(fill="x", pady=(0, 8))
        tk.Label(
            row1, text="Кнопка мыши:", font=("Segoe UI", 10), fg=text_main, bg=bg_card
        ).pack(side="left")

        self.mouse_btn_var = tk.StringVar(value="Левая (ЛКМ)")
        btn_combo = ttk.Combobox(
            row1,
            textvariable=self.mouse_btn_var,
            values=["Левая (ЛКМ)", "Правая (ПКМ)", "Средняя (СКМ)"],
            state="readonly",
            width=18,
        )
        btn_combo.pack(side="right")

        row2 = tk.Frame(card_mode, bg=bg_card)
        row2.pack(fill="x", pady=(0, 8))
        tk.Label(
            row2, text="Режим работы:", font=("Segoe UI", 10), fg=text_main, bg=bg_card
        ).pack(side="left")

        self.mode_var = tk.StringVar(value="Переключение (Toggle)")
        mode_combo = ttk.Combobox(
            row2,
            textvariable=self.mode_var,
            values=["Переключение (Toggle)", "Пока зажата клавиша (Hold)"],
            state="readonly",
            width=22,
        )
        mode_combo.pack(side="right")

        row3 = tk.Frame(card_mode, bg=bg_card)
        row3.pack(fill="x")
        tk.Label(
            row3, text="Горячая клавиша:", font=("Segoe UI", 10), fg=text_main, bg=bg_card
        ).pack(side="left")

        self.hotkey_var = tk.StringVar(value="F6")
        hk_combo = ttk.Combobox(
            row3,
            textvariable=self.hotkey_var,
            values=list(VK_CODES.keys()),
            state="readonly",
            width=18,
        )
        hk_combo.pack(side="right")

        # Блок 3: Дополнительно
        card_extra = tk.Frame(self.root, bg=bg_card, padx=15, pady=10)
        card_extra.pack(fill="x", padx=20, pady=6)

        tk.Checkbutton(
            card_extra,
            text="Поверх всех окон (Always on Top)",
            variable=self.topmost_var,
            command=self._toggle_topmost,
            font=("Segoe UI", 9),
            fg=text_main,
            bg=bg_card,
            selectcolor="#121217",
            activebackground=bg_card,
            activeforeground=text_main,
        ).pack(anchor="w")

        # Статус и счетчик
        status_frame = tk.Frame(self.root, bg=bg_main)
        status_frame.pack(fill="x", padx=20, pady=(10, 6))

        self.status_label = tk.Label(
            status_frame,
            text="● СТАТУС: ВЫКЛЮЧЕН (нажми F6)",
            font=("Segoe UI", 10, "bold"),
            fg="#FF5252",
            bg=bg_main,
        )
        self.status_label.pack(side="left")

        self.counter_label = tk.Label(
            status_frame,
            text="Кликов: 0",
            font=("Segoe UI", 9),
            fg=text_sub,
            bg=bg_main,
        )
        self.counter_label.pack(side="right")

        # Кнопка Старт / Стоп
        self.toggle_btn = tk.Button(
            self.root,
            text="ЗАПУСТИТЬ (F6)",
            command=self.toggle_clicking,
            font=("Segoe UI", 11, "bold"),
            bg=accent,
            fg="#0B0B0E",
            activebackground="#00C853",
            activeforeground="#0B0B0E",
            relief="flat",
            cursor="hand2",
            pady=10,
        )
        self.toggle_btn.pack(fill="x", padx=20, pady=(4, 14))

    def _update_cps_label(self, val):
        self.cps_label.config(text=f"{int(float(val))} CPS")

    def _toggle_topmost(self):
        self.root.attributes("-topmost", self.topmost_var.get())

    def set_running(self, state: bool):
        if self.running == state:
            return
        self.running = state
        hk = self.hotkey_var.get()
        if self.running:
            self.status_label.config(text="● СТАТУС: АКТИВЕН", fg="#00E676")
            self.toggle_btn.config(text=f"ОСТАНОВИТЬ ({hk})", bg="#FF5252", fg="#FFFFFF")
        else:
            self.status_label.config(text=f"● СТАТУС: ВЫКЛЮЧЕН (нажми {hk})", fg="#FF5252")
            self.toggle_btn.config(text=f"ЗАПУСТИТЬ ({hk})", bg="#00E676", fg="#0B0B0E")

    def toggle_clicking(self):
        self.set_running(not self.running)

    def _perform_click(self):
        btn = self.mouse_btn_var.get()
        if "Левая" in btn:
            user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        elif "Правая" in btn:
            user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
            user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
        else:
            user32.mouse_event(MOUSEEVENTF_MIDDLEDOWN, 0, 0, 0, 0)
            user32.mouse_event(MOUSEEVENTF_MIDDLEUP, 0, 0, 0, 0)

    def _click_loop(self):
        while True:
            if self.running:
                self._perform_click()
                self.click_count += 1
                if self.click_count % 5 == 0:
                    try:
                        self.root.after(0, lambda c=self.click_count: self.counter_label.config(text=f"Кликов: {c}"))
                    except Exception:
                        pass

                cps = max(1, self.cps_var.get())
                base_delay = 1.0 / cps
                if self.humanize_var.get():
                    jitter = random.uniform(0.75, 1.25)
                    delay = max(0.005, base_delay * jitter)
                else:
                    delay = base_delay
                time.sleep(delay)
            else:
                time.sleep(0.02)

    def _hotkey_listener(self):
        while True:
            hk_name = self.hotkey_var.get()
            vk = VK_CODES.get(hk_name, 0x75)
            is_down = (user32.GetAsyncKeyState(vk) & 0x8000) != 0
            mode = self.mode_var.get()

            if "Hold" in mode:
                if is_down and not self.running:
                    self.root.after(0, lambda: self.set_running(True))
                elif not is_down and self.running:
                    self.root.after(0, lambda: self.set_running(False))
            else:
                if is_down and not self.hotkey_pressed_prev:
                    self.root.after(0, self.toggle_clicking)

            self.hotkey_pressed_prev = is_down
            time.sleep(0.015)

    def on_close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = NeformalniClickerApp(root)
    root.mainloop()
