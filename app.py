"""صوت+ (Volume Boost) — Windows system-tray app to boost system volume above 100%.

Tray icon (left click opens the slider, right click for presets) drives the
Preamp of Equalizer APO. Run with: python app.py
"""
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

import pystray
from PIL import Image, ImageDraw

import boost_logic as bl
from controller import BoostController

APO_DOWNLOAD_URL = "https://sourceforge.net/projects/equalizerapo/files/latest/download"
WARN_ABOVE = 200  # show distortion warning above this percent


def make_icon_image(active):
    """Draw a simple speaker + up-arrow tray icon."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body = (52, 199, 89) if active else (142, 142, 147)  # green when boosting
    # speaker box + cone
    d.rectangle([10, 26, 22, 38], fill=body)
    d.polygon([(22, 26), (34, 16), (34, 48), (22, 38)], fill=body)
    # up arrow
    d.line([46, 44, 46, 20], fill=body, width=5)
    d.polygon([(40, 26), (52, 26), (46, 14)], fill=body)
    return img


class VolumeBoostApp:
    def __init__(self):
        self.controller = BoostController()
        self._ui_queue = queue.Queue()

        self.root = tk.Tk()
        self.root.title("صوت+  Volume Boost")
        self.root.geometry("340x250")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)
        self._build_window()
        self.root.withdraw()  # start hidden in tray

        self.icon = pystray.Icon(
            "volume_boost",
            make_icon_image(self.controller.enabled),
            "صوت+ Volume Boost",
            menu=self._build_menu(),
        )
        # pump cross-thread UI requests
        self.root.after(100, self._drain_queue)

    # ---------- window ----------
    def _build_window(self):
        pad = {"padx": 16, "pady": 6}
        self.setup_frame = tk.Frame(self.root)
        tk.Label(
            self.setup_frame,
            text="محتاج تثبّت Equalizer APO مرة واحدة\nثم شغّل Configurator واختَر السماعات واعمل Restart",
            justify="center",
            fg="#b00",
        ).pack(**pad)
        tk.Button(
            self.setup_frame, text="تحميل Equalizer APO",
            command=lambda: webbrowser.open(APO_DOWNLOAD_URL),
        ).pack(**pad)
        tk.Button(self.setup_frame, text="أعدت التثبيت — تحقّق", command=self.recheck).pack(**pad)

        self.boost_frame = tk.Frame(self.root)
        self.percent_var = tk.IntVar(value=self.controller.percent)
        self.value_label = tk.Label(self.boost_frame, text="", font=("Segoe UI", 22, "bold"))
        self.value_label.pack(pady=(14, 0))
        self.scale = ttk.Scale(
            self.boost_frame, from_=bl.MIN_PERCENT, to=bl.MAX_PERCENT,
            orient="horizontal", length=280, command=self._on_slider,
        )
        self.scale.set(self.controller.percent)
        self.scale.pack(pady=8)
        self.warn_label = tk.Label(self.boost_frame, text="", fg="#b00", font=("Segoe UI", 9))
        self.warn_label.pack()
        btns = tk.Frame(self.boost_frame)
        btns.pack(pady=8)
        self.toggle_btn = tk.Button(btns, text="", width=12, command=self.toggle)
        self.toggle_btn.grid(row=0, column=0, padx=4)
        tk.Button(btns, text="إعادة ضبط", width=10, command=self.reset).grid(row=0, column=1, padx=4)
        self._refresh_labels()

    def _show_correct_frame(self):
        self.setup_frame.pack_forget()
        self.boost_frame.pack_forget()
        if self.controller.apo_ready():
            self.boost_frame.pack(fill="both", expand=True)
        else:
            self.setup_frame.pack(fill="both", expand=True)

    def _refresh_labels(self):
        p = self.controller.percent
        self.percent_var.set(p)
        self.value_label.config(text="%d%%" % p)
        on = self.controller.enabled
        self.toggle_btn.config(text="إيقاف" if on else "تشغيل")
        self.warn_label.config(
            text="⚠ فوق %d%% ممكن يحصل تشويه" % WARN_ABOVE if p > WARN_ABOVE else ""
        )

    # ---------- actions ----------
    def _on_slider(self, _value):
        if not self.controller.apo_ready():
            return
        percent = int(round(float(self.scale.get())))
        if percent == self.controller.percent:
            self._refresh_labels()
            return
        self._safe_apply(lambda: self.controller.set_percent(percent))

    def toggle(self):
        self._safe_apply(lambda: self.controller.set_enabled(not self.controller.enabled))

    def reset(self):
        self._safe_apply(self.controller.reset)
        self.scale.set(self.controller.percent)

    def set_preset(self, percent):
        def do():
            if not self.controller.apo_ready():
                return
            self.controller.set_percent(percent)
            self.scale.set(self.controller.percent)
        self._enqueue(lambda: self._safe_apply(do))
        self._enqueue(self.show_window)

    def _safe_apply(self, fn):
        try:
            fn()
        except PermissionError:
            messagebox.showerror(
                "صلاحيات ناقصة",
                "الملف داخل Program Files.\nاقفل البرنامج وشغّله كـ Run as administrator.",
            )
            return
        self._refresh_labels()
        self._update_icon()

    def recheck(self):
        self.controller = BoostController()
        self._show_correct_frame()
        self._refresh_labels()
        self._update_icon()

    # ---------- tray / threading ----------
    def _build_menu(self):
        return pystray.Menu(
            pystray.MenuItem("فتح", self._tray_show, default=True),
            pystray.MenuItem("150%", lambda: self.set_preset(150)),
            pystray.MenuItem("200%", lambda: self.set_preset(200)),
            pystray.MenuItem("300%", lambda: self.set_preset(300)),
            pystray.MenuItem("إعادة ضبط (100%)", lambda: self._enqueue(self.reset)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("خروج", self._tray_quit),
        )

    def _update_icon(self):
        try:
            self.icon.icon = make_icon_image(self.controller.enabled)
            self.icon.title = "صوت+  %d%%" % self.controller.percent
        except Exception:
            pass

    def _enqueue(self, fn):
        self._ui_queue.put(fn)

    def _drain_queue(self):
        while True:
            try:
                fn = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as e:  # noqa: BLE001 - keep the loop alive
                print("UI action error:", e, file=sys.stderr)
        self.root.after(100, self._drain_queue)

    def _tray_show(self, _icon=None, _item=None):
        self._enqueue(self.show_window)

    def show_window(self):
        self._show_correct_frame()
        self._refresh_labels()
        self.root.deiconify()
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(300, lambda: self.root.attributes("-topmost", False))

    def hide_window(self):
        self.root.withdraw()

    def _tray_quit(self, _icon=None, _item=None):
        self.icon.stop()
        self._enqueue(self.root.quit)

    def run(self):
        threading.Thread(target=self.icon.run, daemon=True).start()
        self._show_correct_frame()
        self.root.mainloop()


if __name__ == "__main__":
    VolumeBoostApp().run()
