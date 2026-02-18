import customtkinter as ctk
import threading
from GeminiSys import GeminiSys

SIDEBAR_COLOR = "#000000"
CHAT_BG = "#0a0a0a"
INPUT_BG = "#111111"
ACCENT = "#ffffff"
TEXT_COLOR = "#e0e0e0"
BUTTON_HOVER = "#1a1a1a"


class LunaraApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Lunara")
        self.geometry("980x600")
        ctk.set_appearance_mode("Dark")

        self._build_layout()
        self._build_settings_panel()
        self.ai = GeminiSys()

        self.after(100, self._check_api_key)

    def _check_api_key(self):
        if not self.ai.validate_key():
            self._show_api_key_dialog()

    def _change_theme(self, choice):
        ctk.set_appearance_mode(choice)

    def _show_api_key_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("API ключ")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.lift()

        ctk.CTkLabel(dialog, text="Введите Gemini API ключ:", font=ctk.CTkFont(size=14)).pack(pady=(30, 10))

        entry = ctk.CTkEntry(dialog, width=300, placeholder_text="AIza...")
        entry.pack(pady=5)

        error_label = ctk.CTkLabel(dialog, text="", text_color="#ff4444")
        error_label.pack(pady=2)

        def submit():
            key = entry.get().strip()
            if not key:
                return

            self.ai.config.set_api_key(key)

            try:
                self.ai._init_client()
                if self.ai.validate_key():
                    dialog.destroy()
                else:
                    error_label.configure(text="❌ Ключ невалидный, попробуй ещё раз")
            except Exception as e:
                error_label.configure(text=f"❌ Ошибка: {str(e)}")

        ctk.CTkButton(dialog, text="Сохранить", command=submit).pack(pady=10)
        entry.bind("<Return>", lambda e: submit())

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=200,
            fg_color=SIDEBAR_COLOR,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(4, weight=1)

        logo_label = ctk.CTkLabel(
            self.sidebar,
            text="✨Lunara Client",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=ACCENT
        )
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        self.btn_chat = self._sidebar_button("💬  Чат", 1, self.open_chat)
        self.btn_history = self._sidebar_button("🕓  История", 2, self.open_history)
        self.btn_bots = self._sidebar_button("🤖  Боты", 3, self.open_bots)
        self.btn_settings = self._sidebar_button("⚙️  Настройки", 5, self.open_settings)

    def _sidebar_button(self, text, row, command):
        btn = ctk.CTkButton(
            self.sidebar,
            text=text,
            anchor="w",
            fg_color="transparent",
            hover_color=BUTTON_HOVER,
            text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=14),
            height=40,
            command=command
        )
        btn.grid(row=row, column=0, padx=10, pady=5, sticky="ew")
        return btn

    def _build_main(self):
        self.main_frame = ctk.CTkFrame(
            self,
            fg_color=CHAT_BG,
            corner_radius=0
        )
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.chat_area = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color=CHAT_BG,
            corner_radius=10
        )
        self.chat_area.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="nsew")
        self.chat_area.grid_columnconfigure(0, weight=1)

        self._build_input_panel()

    def _build_input_panel(self):
        input_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=INPUT_BG,
            corner_radius=15,
            height=60
        )
        input_frame.grid(row=1, column=0, padx=15, pady=(5, 15), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)
        input_frame.grid_propagate(False)

        self.input_field = ctk.CTkEntry(
            input_frame,
            placeholder_text="Напишите сообщение...",
            fg_color="transparent",
            border_width=0,
            font=ctk.CTkFont(size=14),
            height=40
        )
        self.input_field.grid(row=0, column=0, padx=(15, 5), pady=10, sticky="ew")
        self.input_field.bind("<Return>", self.send_message)

        self.send_btn = ctk.CTkButton(
            input_frame,
            text="➤",
            width=40,
            height=40,
            fg_color=ACCENT,
            hover_color="#c73652",
            corner_radius=10,
            command=self.send_message
        )
        self.send_btn.grid(row=0, column=1, padx=(5, 10), pady=10)

    def add_message(self, text, role="user"):
        is_user = role == "user"

        bubble = ctk.CTkFrame(
            self.chat_area,
            fg_color="#2a2a4e" if is_user else "#1a3a5c",
            corner_radius=12
        )
        bubble.grid(
            row=self.chat_area.grid_size()[1],
            column=0,
            padx=(100, 10) if is_user else (10, 100),
            pady=5,
            sticky="e" if is_user else "w"
        )

        label = ctk.CTkLabel(
            bubble,
            text=text,
            wraplength=500,
            justify="left",
            font=ctk.CTkFont(size=13),
            text_color=TEXT_COLOR
        )
        label.grid(padx=12, pady=8)

        return bubble, label

    def send_message(self, event=None):
        text = self.input_field.get().strip()
        if not text:
            return

        self.add_message(text, role="user")
        self.input_field.delete(0, "end")
        self.send_btn.configure(state="disabled")

        threading.Thread(
            target=self._get_ai_response,
            args=(text,),
            daemon=True
        ).start()

    def _get_ai_response(self, text):
        try:
            bubble, label = self.add_message("", role="ai")
            full_text = ""

            for chunk in self.ai.send_message_stream(text):
                full_text += chunk
                self.after(0, lambda t=full_text: label.configure(text=t))

        except Exception as e:
            error_msg = str(e)
            self.after(0, lambda: self.add_message(f"❌ Ошибка: {error_msg}", role="ai"))
        finally:
            self.after(0, lambda: self.send_btn.configure(state="normal"))

# -------Coming soon ↓---------
    def open_chat(self):
        print("Чат")

    def open_history(self):
        print("История")

    def open_bots(self):
        print("Боты")
# -----------------------------
    def open_settings(self):
        if self.settings_open:
            self._animate_panel(250, 0)
            self.settings_open = False
        else:
            self._animate_panel(0, 250)
            self.settings_open = True

    def _build_settings_panel(self):
        self.settings_open = False
        self.settings_panel = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.settings_panel.place(relx=2.0, rely=0, relheight=1.0, anchor="ne")

        ctk.CTkLabel(self.settings_panel, text="Настройки", font=("Arial", 16, "bold")).pack(pady=20, padx=20)
        ctk.CTkLabel(self.settings_panel, text="Тема:").pack(anchor="w", padx=20)
        ctk.CTkOptionMenu(
            self.settings_panel,
            values=["Dark", "Light"],
            command=self._change_theme
        ).pack(padx=20, pady=5)
        ctk.CTkButton(self.settings_panel, text="✨ Сменить API Key", command=self._show_api_key_dialog).pack(padx=20, pady=5)

    def _animate_panel(self, current, target):
        step = 20
        if current < target:
            current = min(current + step, target)
            self.settings_panel.place(relx=1.0 - (current / self.winfo_width()), rely=0, relheight=1.0, anchor="ne")
            self.after(10, lambda: self._animate_panel(current, target))
        elif current > target:
            current = max(current - step, target)
            if current == 0:
                self.settings_panel.place(relx=2.0, rely=0, relheight=1.0, anchor="ne")
            else:
                self.settings_panel.place(relx=1.0 - (current / self.winfo_width()), rely=0, relheight=1.0, anchor="ne")
            self.after(10, lambda: self._animate_panel(current, target))


if __name__ == "__main__":
    app = LunaraApp()
    app.mainloop()
