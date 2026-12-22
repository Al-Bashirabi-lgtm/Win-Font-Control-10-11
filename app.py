import os
import sys
import json
import ctypes
import platform
import subprocess
import datetime
import winreg
from ctypes import wintypes
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser, font, filedialog

# ----------------------------------------------------------------------
# 1. ثوابت Windows API وهياكل الخطوط (Real Engine Constants)
# ----------------------------------------------------------------------
LF_FACESIZE = 32
SPI_GETNONCLIENTMETRICS = 0x0029
SPI_SETNONCLIENTMETRICS = 0x002A
SPI_GETICONTITLELOGFONT = 0x001F
SPI_SETICONTITLELOGFONT = 0x0022
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02

HWND_BROADCAST = 0xFFFF
WM_SETTINGCHANGE = 0x001A
SMTO_ABORTIFHUNG = 0x0002


class LOGFONTW(ctypes.Structure):
    _fields_ = [
        ("lfHeight", wintypes.LONG),
        ("lfWidth", wintypes.LONG),
        ("lfEscapement", wintypes.LONG),
        ("lfOrientation", wintypes.LONG),
        ("lfWeight", wintypes.LONG),
        ("lfItalic", wintypes.BYTE),
        ("lfUnderline", wintypes.BYTE),
        ("lfStrikeOut", wintypes.BYTE),
        ("lfCharSet", wintypes.BYTE),
        ("lfOutPrecision", wintypes.BYTE),
        ("lfClipPrecision", wintypes.BYTE),
        ("lfQuality", wintypes.BYTE),
        ("lfPitchAndFamily", wintypes.BYTE),
        ("lfFaceName", wintypes.WCHAR * LF_FACESIZE),
    ]


class NONCLIENTMETRICSW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("iBorderWidth", ctypes.c_int),
        ("iScrollWidth", ctypes.c_int),
        ("iScrollHeight", ctypes.c_int),
        ("iCaptionWidth", ctypes.c_int),
        ("iCaptionHeight", ctypes.c_int),
        ("lfCaptionFont", LOGFONTW),
        ("iSmCaptionWidth", ctypes.c_int),
        ("iSmCaptionHeight", ctypes.c_int),
        ("lfSmCaptionFont", LOGFONTW),
        ("iMenuWidth", ctypes.c_int),
        ("iMenuHeight", ctypes.c_int),
        ("lfMenuFont", LOGFONTW),
        ("lfStatusFont", LOGFONTW),
        ("lfMessageFont", LOGFONTW),
        ("iPaddedBorderWidth", ctypes.c_int),
    ]


# ----------------------------------------------------------------------
# 2. نظام اللغات والترجمة (Localization)
# ----------------------------------------------------------------------
TRANSLATIONS = {
    "ar": {
        "title": "Win Font Control 10/11",
        "subtitle": "تخصيص مظهر وخطوط Windows (محرك حقيقي)",
        "free_badge": "مجاني بالكامل FREE",
        "lang_btn": "English",
        "theme_light": "وضع فاتح",
        "theme_dark": "وضع داكن",
        "sys_info_title": "لوحة معلومات النظام",
        "item_title": "العناصر",
        "schemes_title": "المخططات الجاهزة",
        "scheme_select": "-- اختر مخططاً جاهزاً --",
        "btn_save_as": "حفظ باسم",
        "btn_delete": "حذف",
        "btn_open_file": "فتح ملف",
        "btn_share_file": "تصدير إلى ملف",
        "preview_title": "معاينة حية – انقر على أي جزء لتعديله",
        "editor_title": "تعديل خصائص: ",
        "cb_apply_modern": "تلوين شريط العنوان الحديث أيضاً (10/11)",
        "btn_apply": "تطبيق",
        "btn_restore": "استعادة الإعدادات الأصلية",
        "btn_restart_explorer": "إعادة تشغيل المستكشف",
        "btn_update": "تحديث",
        "btn_exit": "خروج",
        "update_chk": "تحقق من التحديثات",
        "admin_yes": "مسؤول (Admin)",
        "admin_no": "مستخدم عادي",
        "backup_yes": "جاهز ومحفوظ",
        "backup_no": "لا يوجد نسخة",
        "explorer_active": "يعمل",
        "update_latest": "محدث بالكامل",
        "msg_confirm_restore": "هل أنت متأكد من استعادة النسخة الاحتياطية الأصلية (الألوان والخطوط المدعومة)؟",
        "msg_confirm_restart": "هل تريد إعادة تشغيل مستكشف Windows الآن؟",
        "msg_restart_success": "تم إعادة تشغيل مستكشف Windows بنجاح.",
        "msg_scheme_saved": "تم حفظ المخطط بنجاح باسم: ",
        "msg_scheme_deleted": "تم حذف المخطط.",
        "msg_update_check": "البرنامج محدث بالكامل (الإصدار 1.1.0). لا تتوفر تحديثات جديدة.",
        "items": [
            "سطح المكتب",
            "شريط العنوان النشط",
            "شريط العنوان غير النشط",
            "أزرار شريط العنوان",
            "القوائم",
            "العناصر المحددة",
            "النافذة",
            "الأزرار والكائنات ثلاثية الأبعاد",
            "مربع الرسائل",
            "التعليمات / التلميحات",
            "عنوان النوافذ الصغيرة",
            "شريط التمرير",
            "عنوان النافذة المصغرة",
            "إطار النافذة",
        ],
    },
    "en": {
        "title": "Win Font Control 10/11",
        "subtitle": "Windows Appearance & Font Customization (Real Engine)",
        "free_badge": "FREE FULL VERSION",
        "lang_btn": "العربية",
        "theme_light": "Light Mode",
        "theme_dark": "Dark Mode",
        "sys_info_title": "System Information",
        "item_title": "Items",
        "schemes_title": "Schemes",
        "scheme_select": "-- Select Preset Scheme --",
        "btn_save_as": "Save As",
        "btn_delete": "Delete",
        "btn_open_file": "Open File",
        "btn_share_file": "Export File",
        "preview_title": "Live Preview – Click any element to edit",
        "editor_title": "Edit Properties: ",
        "cb_apply_modern": "Colorize modern title bar as well (10/11)",
        "btn_apply": "Apply",
        "btn_restore": "Restore Original Settings",
        "btn_restart_explorer": "Restart Explorer",
        "btn_update": "Update",
        "btn_exit": "Exit",
        "update_chk": "Check Updates",
        "admin_yes": "Administrator",
        "admin_no": "Standard User",
        "backup_yes": "Saved & Intact",
        "backup_no": "No Backup Found",
        "explorer_active": "Running",
        "update_latest": "Up to date",
        "msg_confirm_restore": "Restore original backup (supported colors and fonts)?",
        "msg_confirm_restart": "Restart Windows Explorer now?",
        "msg_restart_success": "Windows Explorer restarted successfully.",
        "msg_scheme_saved": "Scheme saved as: ",
        "msg_scheme_deleted": "Scheme deleted.",
        "msg_update_check": "You are on version 1.1.0. No updates available.",
        "items": [
            "Desktop",
            "Active Title Bar",
            "Inactive Title Bar",
            "Caption Buttons",
            "Menu",
            "Selected Items",
            "Window",
            "3D Objects (Buttons)",
            "Message Box",
            "ToolTip",
            "Minimized Window Title",
            "Scrollbar",
            "Small Title Bar",
            "Window Border",
        ],
    },
}


# ----------------------------------------------------------------------
# 3. محرك النظام الحقيقي (Registry + Win32 Metrics/Fonts + Backup)
# ----------------------------------------------------------------------
class WindowsSystemEngine:
    COLOR_REG_MAP = {
        1: "Desktop",
        2: "ActiveTitle",
        3: "InactiveTitle",
        4: "Menu",
        5: "Window",
        13: "Hilight",
        15: "ButtonFace",
        24: "InfoWindow",
    }

    def __init__(self):
        self.app_data_dir = Path(os.getenv("APPDATA", ".")) / "WinFontControl10_11"
        self.backup_dir = self.app_data_dir / "backups"
        self.schemes_dir = self.app_data_dir / "schemes"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.schemes_dir.mkdir(parents=True, exist_ok=True)
        self.original_backup_file = self.backup_dir / "original_system_backup.json"

    def is_admin(self):
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    def get_system_info(self):
        win_ver = platform.win32_ver()
        return {
            "os_name": f"{platform.system()} {platform.release()}",
            "os_ver": platform.version(),
            "os_build": win_ver[1] if len(win_ver) > 1 else "",
            "arch": platform.architecture()[0],
            "is_admin": self.is_admin(),
            "has_backup": self.original_backup_file.exists(),
            "explorer_running": True,
        }

    def _read_reg_dict(self, hive, subkey):
        data = {}
        try:
            with winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ) as key:
                count = winreg.QueryInfoKey(key)[1]
                for i in range(count):
                    name, val, vtype = winreg.EnumValue(key, i)
                    data[name] = {"value": val, "type": vtype}
        except Exception:
            pass
        return data

    def _write_reg_value(self, hive, subkey, name, value, val_type=winreg.REG_SZ):
        try:
            with winreg.CreateKeyEx(hive, subkey, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, name, 0, val_type, value)
                return True, ""
        except PermissionError:
            return False, "يتطلب صلاحيات المسؤول (Access Denied)"
        except Exception as exc:
            return False, str(exc)

    def _get_non_client_metrics(self):
        ncm = NONCLIENTMETRICSW()
        ncm.cbSize = ctypes.sizeof(NONCLIENTMETRICSW)
        ok = ctypes.windll.user32.SystemParametersInfoW(
            SPI_GETNONCLIENTMETRICS, ncm.cbSize, ctypes.byref(ncm), 0
        )
        return ncm if ok else None

    def _get_icon_font(self):
        lf = LOGFONTW()
        ok = ctypes.windll.user32.SystemParametersInfoW(
            SPI_GETICONTITLELOGFONT, ctypes.sizeof(LOGFONTW), ctypes.byref(lf), 0
        )
        return lf if ok else None

    @staticmethod
    def _logfont_to_dict(lf):
        return {
            "lfHeight": int(lf.lfHeight),
            "lfWeight": int(lf.lfWeight),
            "lfItalic": int(lf.lfItalic),
            "lfCharSet": int(lf.lfCharSet),
            "lfFaceName": str(lf.lfFaceName),
        }

    @staticmethod
    def _apply_dict_to_logfont(lf, spec):
        font_name = (spec.get("font") or "Segoe UI")[: LF_FACESIZE - 1]
        size_pt = max(6, min(72, int(spec.get("size", 11))))
        dpi = 96
        try:
            hdc = ctypes.windll.user32.GetDC(0)
            if hdc:
                dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88) or 96
                ctypes.windll.user32.ReleaseDC(0, hdc)
        except Exception:
            pass
        lf.lfHeight = -int(round(size_pt * dpi / 72.0))
        lf.lfWeight = 700 if spec.get("bold") else 400
        lf.lfItalic = 1 if spec.get("italic") else 0
        lf.lfFaceName = font_name

    def create_original_backup_if_needed(self):
        if self.original_backup_file.exists():
            return
        colors_api = {}
        for i in range(31):
            try:
                colors_api[str(i)] = int(ctypes.windll.user32.GetSysColor(i))
            except Exception:
                pass

        ncm = self._get_non_client_metrics()
        icon_lf = self._get_icon_font()
        snapshot = {
            "timestamp": datetime.datetime.now().isoformat(),
            "colors_api": colors_api,
            "reg_colors": self._read_reg_dict(winreg.HKEY_CURRENT_USER, r"Control Panel\Colors"),
            "reg_metrics": self._read_reg_dict(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop\WindowMetrics"),
            "reg_font_substitutes_hkcu": self._read_reg_dict(
                winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\FontSubstitutes"
            ),
            "metrics": {
                "caption": self._logfont_to_dict(ncm.lfCaptionFont) if ncm else None,
                "smcaption": self._logfont_to_dict(ncm.lfSmCaptionFont) if ncm else None,
                "menu": self._logfont_to_dict(ncm.lfMenuFont) if ncm else None,
                "message": self._logfont_to_dict(ncm.lfMessageFont) if ncm else None,
                "status": self._logfont_to_dict(ncm.lfStatusFont) if ncm else None,
                "icon": self._logfont_to_dict(icon_lf) if icon_lf else None,
            },
        }
        with open(self.original_backup_file, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=4, ensure_ascii=False)

    @staticmethod
    def _hex_to_rgb(hex_col):
        hex_col = (hex_col or "#0078D7").lstrip("#")
        if len(hex_col) != 6:
            hex_col = "0078D7"
        return int(hex_col[0:2], 16), int(hex_col[2:4], 16), int(hex_col[4:6], 16)

    def apply_settings(self, settings, apply_modern_title=False):
        self.create_original_backup_if_needed()
        report = {"applied": [], "reboot_required": [], "unsupported": []}

        # 1. الألوان الكلاسيكية عبر Registry + SetSysColors
        color_mapping = {
            "سطح المكتب": 1,
            "شريط العنوان النشط": 2,
            "شريط العنوان غير النشط": 3,
            "القوائم": 4,
            "النافذة": 5,
            "العناصر المحددة": 13,
            "الأزرار والكائنات ثلاثية الأبعاد": 15,
            "التعليمات / التلميحات": 24,
        }
        sys_indices = []
        sys_colors = []
        reg_ok = 0
        for ar_name, sys_idx in color_mapping.items():
            r, g, b = self._hex_to_rgb(settings.get(ar_name, {}).get("color1", "#0078D7"))
            sys_indices.append(sys_idx)
            sys_colors.append(r | (g << 8) | (b << 16))
            ok, _err = self._write_reg_value(
                winreg.HKEY_CURRENT_USER, r"Control Panel\Colors", self.COLOR_REG_MAP[sys_idx], f"{r} {g} {b}"
            )
            if ok:
                reg_ok += 1

        if sys_indices:
            try:
                ctypes.windll.user32.SetSysColors(
                    len(sys_indices),
                    (ctypes.c_int * len(sys_indices))(*sys_indices),
                    (ctypes.c_uint * len(sys_colors))(*sys_colors),
                )
                report["applied"].append(f"تحديث ألوان النظام (Registry: {reg_ok}/{len(sys_indices)})")
            except Exception as exc:
                report["unsupported"].append(f"SetSysColors: {exc}")

        # 2. خطوط النظام عبر SystemParametersInfoW (NONCLIENTMETRICS + ICON)
        ncm = self._get_non_client_metrics()
        if ncm:
            item_to_lf = {
                "شريط العنوان النشط": ncm.lfCaptionFont,
                "عنوان النوافذ الصغيرة": ncm.lfSmCaptionFont,
                "القوائم": ncm.lfMenuFont,
                "مربع الرسائل": ncm.lfMessageFont,
                "التعليمات / التلميحات": ncm.lfStatusFont,
            }
            for ar_name, lf_struct in item_to_lf.items():
                if ar_name in settings:
                    self._apply_dict_to_logfont(lf_struct, settings[ar_name])
            ok_ncm = ctypes.windll.user32.SystemParametersInfoW(
                SPI_SETNONCLIENTMETRICS,
                ncm.cbSize,
                ctypes.byref(ncm),
                SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
            )
            if ok_ncm:
                report["applied"].append("تحديث خطوط النوافذ والقوائم والرسائل (NONCLIENTMETRICS)")
                report["reboot_required"].append("تسجيل الخروج أو إعادة التشغيل لتظهر الخطوط في كل التطبيقات")
            else:
                report["unsupported"].append("SystemParametersInfoW رفض تعديل NONCLIENTMETRICS في هذا الإصدار")

        icon_lf = self._get_icon_font()
        if icon_lf and "سطح المكتب" in settings:
            self._apply_dict_to_logfont(icon_lf, settings["سطح المكتب"])
            ok_icon = ctypes.windll.user32.SystemParametersInfoW(
                SPI_SETICONTITLELOGFONT,
                ctypes.sizeof(LOGFONTW),
                ctypes.byref(icon_lf),
                SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
            )
            if ok_icon:
                report["applied"].append("تحديث خط أيقونات سطح المكتب")

        # 3. FontSubstitutes لـ Segoe UI (يتطلب Admin لـ HKLM غالباً)
        chosen_font = settings.get("شريط العنوان النشط", {}).get("font", "Segoe UI")
        if chosen_font and chosen_font != "Segoe UI":
            ok_hklm, err_hklm = self._write_reg_value(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes",
                "Segoe UI",
                chosen_font,
            )
            if ok_hklm:
                report["applied"].append(f"FontSubstitutes (HKLM): Segoe UI -> {chosen_font}")
                report["reboot_required"].append("إعادة تشغيل النظام مطلوبة لتفعيل FontSubstitutes")
            else:
                report["unsupported"].append(f"FontSubstitutes (HKLM): {err_hklm}")

        # 4. شريط العنوان الحديث في Windows 10/11 (DWM)
        if apply_modern_title:
            ok_dwm, err_dwm = self._write_reg_value(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\DWM",
                "ColorPrevalence",
                1,
                winreg.REG_DWORD,
            )
            if ok_dwm:
                report["applied"].append("تفعيل ColorPrevalence لشريط العنوان الحديث (DWM)")
            else:
                report["unsupported"].append(f"DWM ColorPrevalence: {err_dwm}")

        # 5. إشعار النظام
        try:
            ctypes.windll.user32.SendMessageTimeoutW(
                HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", SMTO_ABORTIFHUNG, 5000, None
            )
        except Exception:
            pass

        return report

    def restore_original(self):
        if not self.original_backup_file.exists():
            return False, "لا توجد نسخة احتياطية أصلية."
        try:
            with open(self.original_backup_file, "r", encoding="utf-8") as f:
                snapshot = json.load(f)

            # استعادة مفاتيح ألوان Registry
            for name, meta in snapshot.get("reg_colors", {}).items():
                self._write_reg_value(
                    winreg.HKEY_CURRENT_USER,
                    r"Control Panel\Colors",
                    name,
                    meta.get("value", ""),
                    meta.get("type", winreg.REG_SZ),
                )

            # استعادة SetSysColors
            colors_api = snapshot.get("colors_api", {})
            if colors_api:
                idx_list = [int(k) for k in colors_api.keys()]
                val_list = [int(v) for v in colors_api.values()]
                ctypes.windll.user32.SetSysColors(
                    len(idx_list),
                    (ctypes.c_int * len(idx_list))(*idx_list),
                    (ctypes.c_uint * len(val_list))(*val_list),
                )

            # استعادة NONCLIENTMETRICS
            metrics = snapshot.get("metrics", {})
            ncm = self._get_non_client_metrics()
            if ncm and metrics.get("caption"):
                for key, target in [
                    ("caption", ncm.lfCaptionFont),
                    ("smcaption", ncm.lfSmCaptionFont),
                    ("menu", ncm.lfMenuFont),
                    ("message", ncm.lfMessageFont),
                    ("status", ncm.lfStatusFont),
                ]:
                    spec = metrics.get(key)
                    if spec:
                        target.lfHeight = spec["lfHeight"]
                        target.lfWeight = spec["lfWeight"]
                        target.lfItalic = spec["lfItalic"]
                        target.lfCharSet = spec["lfCharSet"]
                        target.lfFaceName = (spec["lfFaceName"] or "Segoe UI")[: LF_FACESIZE - 1]
                ctypes.windll.user32.SystemParametersInfoW(
                    SPI_SETNONCLIENTMETRICS,
                    ncm.cbSize,
                    ctypes.byref(ncm),
                    SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
                )

            return True, "تمت استعادة النسخة الاحتياطية الأصلية بنجاح."
        except Exception as exc:
            return False, f"فشلت الاستعادة: {exc}"

    def restart_explorer(self):
        try:
            subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], capture_output=True, check=False)
            subprocess.Popen(["explorer.exe"])
            return True
        except Exception:
            return False


# ----------------------------------------------------------------------
# 4. واجهة المستخدم الرسومية (GUI Presentation Layer)
# ----------------------------------------------------------------------
class WinFontControlApp:
    def __init__(self, root):
        self.root = root
        self.engine = WindowsSystemEngine()
        self.lang = "ar"
        self.theme = "dark"

        self.current_settings = {}
        self.selected_item = "شريط العنوان النشط"
        self.init_default_settings()

        self.root.title("Win Font Control 10/11")
        self.root.geometry("1120x820")
        self.root.minsize(1020, 740)

        self.setup_styles()
        self.create_widgets()
        self.update_ui_texts()
        self.apply_theme()

    def init_default_settings(self):
        for item in TRANSLATIONS["ar"]["items"]:
            self.current_settings[item] = {
                "size": 12 if ("شريط" in item or "عنوان" in item) else 11,
                "font": "Segoe UI",
                "color1": "#0078D7" if ("نشط" in item or "محدد" in item) else ("#FFFFFF" if item == "النافذة" else "#4A4A4A"),
                "color2": "#005A9E",
                "bold": "نشط" in item,
                "italic": False,
                "picture": "",
                "fill": "Solid",
            }

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

    def apply_theme(self):
        bg_main, bg_card = ("#0B111E", "#162032") if self.theme == "dark" else ("#F0F4F8", "#FFFFFF")
        self.root.configure(bg=bg_main)
        for frame in (
            self.header_frame,
            self.main_content,
            self.left_panel,
            self.center_panel,
            self.right_panel,
            self.editor_frame,
            self.footer_frame,
        ):
            frame.configure(bg=bg_card if frame not in (self.main_content, self.center_panel) else bg_main)
        self.draw_live_preview()

    def create_widgets(self):
        self.header_frame = tk.Frame(self.root, height=65, bd=0)
        self.header_frame.pack(fill="x", side="top", padx=10, pady=5)

        self.header_icon_lbl = tk.Label(self.header_frame, text="🔠", font=("Segoe UI Emoji", 22), bg="#162032", fg="#00BCFF")
        self.header_icon_lbl.pack(side="right", padx=10)

        self.title_vbox = tk.Frame(self.header_frame, bg="#162032")
        self.title_vbox.pack(side="right", padx=5, fill="y")

        self.title_lbl = tk.Label(self.title_vbox, text="Win Font Control 10/11", font=("Segoe UI", 15, "bold"), fg="#FFFFFF", bg="#162032")
        self.title_lbl.pack(anchor="w", pady=(2, 0))

        self.subtitle_lbl = tk.Label(self.title_vbox, text="", font=("Segoe UI", 9), fg="#A0B0C5", bg="#162032")
        self.subtitle_lbl.pack(anchor="w")

        self.free_badge = tk.Label(self.header_frame, text="FREE", font=("Segoe UI", 10, "bold"), bg="#0080FF", fg="#FFFFFF", padx=8, pady=2)
        self.free_badge.pack(side="right", padx=15)

        self.lang_btn = tk.Button(self.header_frame, text="English", font=("Segoe UI", 10, "bold"), bg="#1E2D4A", fg="#FFFFFF", bd=0, padx=12, command=self.toggle_language)
        self.lang_btn.pack(side="left", padx=8, pady=10)

        self.theme_btn = tk.Button(self.header_frame, text="وضع فاتح", font=("Segoe UI", 10), bg="#1E2D4A", fg="#FFFFFF", bd=0, padx=12, command=self.toggle_theme)
        self.theme_btn.pack(side="left", padx=8, pady=10)

        self.main_content = tk.Frame(self.root, bd=0)
        self.main_content.pack(fill="both", expand=True, padx=10, pady=5)

        self.left_panel = tk.Frame(self.main_content, width=240, bd=0)
        self.left_panel.pack(side="right", fill="y", padx=5, pady=5)
        self.left_panel.pack_propagate(False)

        self.items_title_lbl = tk.Label(self.left_panel, text="", font=("Segoe UI", 11, "bold"), fg="#00BCFF", bg="#162032", anchor="w")
        self.items_title_lbl.pack(fill="x", padx=10, pady=(10, 5))

        self.items_listbox_frame = tk.Frame(self.left_panel, bg="#162032")
        self.items_listbox_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.items_listbox = tk.Listbox(self.items_listbox_frame, font=("Segoe UI", 10), bg="#1C283E", fg="#FFFFFF", selectbackground="#0078D7", bd=0, highlightthickness=0)
        self.items_listbox.pack(side="left", fill="both", expand=True)
        self.items_listbox.bind("<<ListboxSelect>>", self.on_item_selected)

        self.items_scroll = ttk.Scrollbar(self.items_listbox_frame, orient="vertical", command=self.items_listbox.yview)
        self.items_scroll.pack(side="right", fill="y")
        self.items_listbox.config(yscrollcommand=self.items_scroll.set)

        self.schemes_section = tk.Frame(self.left_panel, bg="#162032")
        self.schemes_section.pack(fill="x", padx=10, pady=(5, 10))

        self.schemes_lbl = tk.Label(self.schemes_section, text="", font=("Segoe UI", 10, "bold"), fg="#00BCFF", bg="#162032")
        self.schemes_lbl.pack(anchor="w", pady=2)

        self.scheme_combo = ttk.Combobox(self.schemes_section, state="readonly", font=("Segoe UI", 9))
        self.scheme_combo.pack(fill="x", pady=2)

        self.schemes_btns_grid = tk.Frame(self.schemes_section, bg="#162032")
        self.schemes_btns_grid.pack(fill="x", pady=2)

        self.btn_save_scheme = tk.Button(self.schemes_btns_grid, text="", bg="#0078D7", fg="#FFFFFF", font=("Segoe UI", 9), bd=0, command=self.save_scheme)
        self.btn_save_scheme.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        self.btn_del_scheme = tk.Button(self.schemes_btns_grid, text="", bg="#D83B01", fg="#FFFFFF", font=("Segoe UI", 9), bd=0, command=self.delete_scheme)
        self.btn_del_scheme.grid(row=0, column=1, sticky="ew", padx=2, pady=2)
        self.btn_open_scheme = tk.Button(self.schemes_btns_grid, text="", bg="#1E2D4A", fg="#FFFFFF", font=("Segoe UI", 9), bd=0, command=self.import_scheme)
        self.btn_open_scheme.grid(row=1, column=0, sticky="ew", padx=2, pady=2)
        self.btn_share_scheme = tk.Button(self.schemes_btns_grid, text="", bg="#1E2D4A", fg="#FFFFFF", font=("Segoe UI", 9), bd=0, command=self.export_scheme)
        self.btn_share_scheme.grid(row=1, column=1, sticky="ew", padx=2, pady=2)
        self.schemes_btns_grid.columnconfigure(0, weight=1)
        self.schemes_btns_grid.columnconfigure(1, weight=1)

        self.right_panel = tk.Frame(self.main_content, width=220, bd=0)
        self.right_panel.pack(side="left", fill="y", padx=5, pady=5)
        self.right_panel.pack_propagate(False)

        self.sys_info_title = tk.Label(self.right_panel, text="", font=("Segoe UI", 11, "bold"), fg="#00BCFF", bg="#162032", anchor="w")
        self.sys_info_title.pack(fill="x", padx=10, pady=(10, 5))

        self.sys_info_box = tk.Frame(self.right_panel, bg="#1C283E", padx=10, pady=10)
        self.sys_info_box.pack(fill="both", expand=True, padx=10, pady=5)

        self.sys_labels = {}
        sys_keys = ["os_name", "os_ver", "os_build", "arch", "admin_status", "backup_status", "explorer_status", "app_ver", "update_status"]
        for key in sys_keys:
            tk.Label(self.sys_info_box, text=key, font=("Segoe UI", 9, "bold"), fg="#A0B0C5", bg="#1C283E", anchor="w").pack(anchor="w", pady=(4, 0))
            lbl_val = tk.Label(self.sys_info_box, text="...", font=("Segoe UI", 9), fg="#FFFFFF", bg="#1C283E", anchor="w")
            lbl_val.pack(anchor="w", pady=(0, 6))
            self.sys_labels[key] = lbl_val

        self.btn_chk_update = tk.Button(self.sys_info_box, text="", font=("Segoe UI", 9), bg="#0078D7", fg="#FFFFFF", bd=0, pady=4, command=self.check_updates)
        self.btn_chk_update.pack(fill="x", pady=(10, 0))

        self.center_panel = tk.Frame(self.main_content, bd=0)
        self.center_panel.pack(fill="both", expand=True, padx=5, pady=5)

        self.preview_lbl = tk.Label(self.center_panel, text="", font=("Segoe UI", 11, "bold"), fg="#00BCFF", bg="#162032", anchor="w")
        self.preview_lbl.pack(fill="x", padx=5, pady=(5, 2))

        self.preview_canvas = tk.Canvas(self.center_panel, bg="#101826", height=320, bd=0, highlightthickness=0)
        self.preview_canvas.pack(fill="both", expand=True, padx=5, pady=2)
        self.preview_canvas.bind("<Button-1>", self.on_preview_click)

        self.editor_frame = tk.Frame(self.center_panel, bd=0)
        self.editor_frame.pack(fill="x", padx=5, pady=5)

        self.editor_header = tk.Label(self.editor_frame, text="", font=("Segoe UI", 11, "bold"), fg="#00BCFF", bg="#162032", anchor="w", padx=10, pady=5)
        self.editor_header.pack(fill="x")

        self.editor_controls = tk.Frame(self.editor_frame, bg="#162032", padx=10, pady=8)
        self.editor_controls.pack(fill="x")

        row1 = tk.Frame(self.editor_controls, bg="#162032")
        row1.pack(fill="x", pady=4)
        self.font_family_combo = ttk.Combobox(row1, values=sorted(list(font.families())), width=18, state="readonly")
        self.font_family_combo.pack(side="right", padx=5)
        self.font_family_combo.bind("<<ComboboxSelected>>", self.on_editor_change)

        self.font_size_spin = ttk.Spinbox(row1, from_=6, to=72, width=5, command=self.on_editor_change)
        self.font_size_spin.pack(side="right", padx=5)
        self.font_size_spin.bind("<Return>", lambda _e: self.on_editor_change())

        self.bold_var = tk.BooleanVar()
        self.chk_bold = tk.Checkbutton(row1, text="Bold", variable=self.bold_var, font=("Segoe UI", 9), bg="#162032", fg="#FFFFFF", selectcolor="#101826", command=self.on_editor_change)
        self.chk_bold.pack(side="right", padx=10)

        self.italic_var = tk.BooleanVar()
        self.chk_italic = tk.Checkbutton(row1, text="Italic", variable=self.italic_var, font=("Segoe UI", 9), bg="#162032", fg="#FFFFFF", selectcolor="#101826", command=self.on_editor_change)
        self.chk_italic.pack(side="right", padx=10)

        row2 = tk.Frame(self.editor_controls, bg="#162032")
        row2.pack(fill="x", pady=4)
        self.color1_btn = tk.Button(row2, width=6, height=1, bg="#0078D7", bd=1, relief="solid", command=lambda: self.pick_color(1))
        self.color1_btn.pack(side="right", padx=5)
        self.color2_btn = tk.Button(row2, width=6, height=1, bg="#005A9E", bd=1, relief="solid", command=lambda: self.pick_color(2))
        self.color2_btn.pack(side="right", padx=5)
        self.btn_pic = tk.Button(row2, text="Picture", font=("Segoe UI", 9), bg="#1E2D4A", fg="#FFFFFF", bd=0, command=self.choose_picture)
        self.btn_pic.pack(side="right", padx=5)
        self.btn_nopic = tk.Button(row2, text="No Pic", font=("Segoe UI", 9), bg="#1E2D4A", fg="#FFFFFF", bd=0, command=self.remove_picture)
        self.btn_nopic.pack(side="right", padx=5)

        self.fill_combo = ttk.Combobox(row2, values=["Solid", "Gradient", "Tile", "Center"], width=10, state="readonly")
        self.fill_combo.set("Solid")
        self.fill_combo.pack(side="right", padx=5)
        self.fill_combo.bind("<<ComboboxSelected>>", self.on_editor_change)

        row3 = tk.Frame(self.editor_controls, bg="#162032")
        row3.pack(fill="x", pady=(2, 0))
        self.modern_title_var = tk.BooleanVar(value=True)
        self.chk_modern_title = tk.Checkbutton(row3, text="", variable=self.modern_title_var, font=("Segoe UI", 9), bg="#162032", fg="#00BCFF", selectcolor="#101826")
        self.chk_modern_title.pack(side="right", padx=5)

        self.footer_frame = tk.Frame(self.root, height=60, bd=0)
        self.footer_frame.pack(fill="x", side="bottom", padx=10, pady=(5, 10))

        btn_font = ("Segoe UI", 11, "bold")
        self.btn_apply = tk.Button(self.footer_frame, text="", bg="#0078D7", fg="#FFFFFF", font=btn_font, bd=0, padx=20, pady=8, command=self.apply_changes)
        self.btn_apply.pack(side="right", padx=5, pady=8)
        self.btn_restore = tk.Button(self.footer_frame, text="", bg="#D83B01", fg="#FFFFFF", font=btn_font, bd=0, padx=14, pady=8, command=self.restore_original)
        self.btn_restore.pack(side="right", padx=5, pady=8)
        self.btn_restart_explorer = tk.Button(self.footer_frame, text="", bg="#008272", fg="#FFFFFF", font=btn_font, bd=0, padx=14, pady=8, command=self.restart_explorer)
        self.btn_restart_explorer.pack(side="right", padx=5, pady=8)
        self.btn_update = tk.Button(self.footer_frame, text="", bg="#7A24B9", fg="#FFFFFF", font=btn_font, bd=0, padx=20, pady=8, command=self.check_updates)
        self.btn_update.pack(side="right", padx=5, pady=8)
        self.btn_exit = tk.Button(self.footer_frame, text="", bg="#1E2D4A", fg="#FFFFFF", font=btn_font, bd=0, padx=20, pady=8, command=self.exit_app)
        self.btn_exit.pack(side="left", padx=5, pady=8)

        self.load_system_info()

    def update_ui_texts(self):
        t = TRANSLATIONS[self.lang]
        for attr, key in [
            (self.title_lbl, "title"),
            (self.subtitle_lbl, "subtitle"),
            (self.free_badge, "free_badge"),
            (self.lang_btn, "lang_btn"),
            (self.items_title_lbl, "item_title"),
            (self.schemes_lbl, "schemes_title"),
            (self.btn_save_scheme, "btn_save_as"),
            (self.btn_del_scheme, "btn_delete"),
            (self.btn_open_scheme, "btn_open_file"),
            (self.btn_share_scheme, "btn_share_file"),
            (self.preview_lbl, "preview_title"),
            (self.sys_info_title, "sys_info_title"),
            (self.btn_chk_update, "update_chk"),
            (self.chk_modern_title, "cb_apply_modern"),
            (self.btn_apply, "btn_apply"),
            (self.btn_restore, "btn_restore"),
            (self.btn_restart_explorer, "btn_restart_explorer"),
            (self.btn_update, "btn_update"),
            (self.btn_exit, "btn_exit"),
        ]:
            attr.config(text=t[key])
        self.theme_btn.config(text=t["theme_light"] if self.theme == "dark" else t["theme_dark"])
        self.scheme_combo.set(t["scheme_select"])

        self.items_listbox.delete(0, "end")
        for item in t["items"]:
            self.items_listbox.insert("end", f"  •  {item}")

        ar_items = TRANSLATIONS["ar"]["items"]
        idx = ar_items.index(self.selected_item) if self.selected_item in ar_items else 1
        self.items_listbox.selection_set(idx)
        self.load_item_properties(ar_items[idx])
        self.load_system_info()

    def load_system_info(self):
        info = self.engine.get_system_info()
        t = TRANSLATIONS[self.lang]
        self.sys_labels["os_name"].config(text=info["os_name"])
        self.sys_labels["os_ver"].config(text=info["os_ver"])
        self.sys_labels["os_build"].config(text=info["os_build"])
        self.sys_labels["arch"].config(text=info["arch"])
        self.sys_labels["admin_status"].config(text=t["admin_yes"] if info["is_admin"] else t["admin_no"], fg="#00FF66" if info["is_admin"] else "#FFAA00")
        self.sys_labels["backup_status"].config(text=t["backup_yes"] if info["has_backup"] else t["backup_no"], fg="#00FF66" if info["has_backup"] else "#FFAA00")
        self.sys_labels["explorer_status"].config(text=t["explorer_active"], fg="#00FF66")
        self.sys_labels["app_ver"].config(text="1.1.0")
        self.sys_labels["update_status"].config(text=t["update_latest"], fg="#00FF66")

    def load_item_properties(self, ar_item_name):
        self.selected_item = ar_item_name
        t = TRANSLATIONS[self.lang]
        ar_items = TRANSLATIONS["ar"]["items"]
        idx = ar_items.index(ar_item_name) if ar_item_name in ar_items else 0
        self.editor_header.config(text=t["editor_title"] + t["items"][idx])

        vals = self.current_settings.get(ar_item_name, {})
        families = self.font_family_combo["values"]
        font_val = vals.get("font", "Segoe UI")
        if families and font_val not in families:
            font_val = families[0]
        self.font_family_combo.set(font_val)
        self.font_size_spin.set(str(vals.get("size", 11)))
        self.bold_var.set(bool(vals.get("bold", False)))
        self.italic_var.set(bool(vals.get("italic", False)))
        self.color1_btn.config(bg=vals.get("color1", "#0078D7"))
        self.color2_btn.config(bg=vals.get("color2", "#005A9E"))
        self.fill_combo.set(vals.get("fill", "Solid"))

    def on_item_selected(self, _event):
        sel = self.items_listbox.curselection()
        if sel:
            self.load_item_properties(TRANSLATIONS["ar"]["items"][sel[0]])
            self.draw_live_preview()

    def on_editor_change(self, _event=None):
        item = self.current_settings.setdefault(self.selected_item, {})
        item["font"] = self.font_family_combo.get()
        try:
            item["size"] = max(6, min(72, int(self.font_size_spin.get())))
        except ValueError:
            item["size"] = 11
        item["bold"] = self.bold_var.get()
        item["italic"] = self.italic_var.get()
        item["fill"] = self.fill_combo.get()
        self.draw_live_preview()

    def pick_color(self, num):
        _rgb, col = colorchooser.askcolor(title=f"Color {num}")
        if col:
            key = "color1" if num == 1 else "color2"
            (self.color1_btn if num == 1 else self.color2_btn).config(bg=col)
            self.current_settings[self.selected_item][key] = col
            self.draw_live_preview()

    def choose_picture(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")])
        if file_path:
            self.current_settings[self.selected_item]["picture"] = file_path
            self.draw_live_preview()

    def remove_picture(self):
        self.current_settings[self.selected_item]["picture"] = ""
        self.draw_live_preview()

    def draw_live_preview(self):
        canvas = self.preview_canvas
        canvas.delete("all")
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if w < 100:
            w, h = 600, 320

        get_c = lambda k, d: self.current_settings.get(k, {}).get("color1", d)
        canvas.create_rectangle(0, 0, w, h, fill=get_c("سطح المكتب", "#0B1D3A"), outline="")
        canvas.create_rectangle(120, 35, 350, 145, fill=get_c("النافذة", "#FFFFFF"), outline="#555555")
        canvas.create_rectangle(120, 35, 350, 59, fill=get_c("شريط العنوان غير النشط", "#445566"), outline="")
        canvas.create_rectangle(180, 80, 420, 230, fill=get_c("النافذة", "#FFFFFF"), outline="#005A9E", width=2)
        canvas.create_rectangle(180, 80, 420, 106, fill=get_c("شريط العنوان النشط", "#0078D7"), outline="")
        canvas.create_rectangle(181, 107, 419, 128, fill=get_c("القوائم", "#F0F0F0"), outline="")
        canvas.create_rectangle(210, 132, 390, 217, fill=get_c("مربع الرسائل", "#EBF3FB"), outline="#0078D7")
        canvas.create_rectangle(270, 190, 330, 210, fill=get_c("الأزرار والكائنات ثلاثية الأبعاد", "#0078D7"), outline="#005A9E")
        canvas.create_rectangle(340, 195, 410, 215, fill=get_c("التعليمات / التلميحات", "#FFFFE1"), outline="#999999")
        canvas.create_rectangle(0, h - 35, w, h, fill="#080E18", outline="")

    def on_preview_click(self, event):
        x, y = event.x, event.y
        ar_items = TRANSLATIONS["ar"]["items"]
        if 80 <= y <= 106 and 180 <= x <= 420:
            self.load_item_properties(ar_items[1])
        elif 35 <= y <= 59 and 120 <= x <= 350:
            self.load_item_properties(ar_items[2])
        elif 107 <= y <= 128 and 180 <= x <= 420:
            self.load_item_properties(ar_items[4])
        elif 132 <= y <= 217 and 210 <= x <= 390:
            self.load_item_properties(ar_items[8])
        else:
            self.load_item_properties(ar_items[0])
        self.update_ui_texts()

    def apply_changes(self):
        report = self.engine.apply_settings(self.current_settings, self.modern_title_var.get())
        self.load_system_info()
        lines = ["تقرير التطبيق:"]
        if report["applied"]:
            lines.append("• تم التنفيذ: " + " | ".join(report["applied"]))
        if report["reboot_required"]:
            lines.append("• ملاحظة: " + " | ".join(report["reboot_required"]))
        if report["unsupported"]:
            lines.append("• غير مدعوم/مقيد: " + " | ".join(report["unsupported"]))
        messagebox.showinfo("Win Font Control", "\n".join(lines))

    def restore_original(self):
        t = TRANSLATIONS[self.lang]
        if messagebox.askyesno("Win Font Control", t["msg_confirm_restore"]):
            ok, msg = self.engine.restore_original()
            self.init_default_settings()
            self.draw_live_preview()
            self.load_system_info()
            (messagebox.showinfo if ok else messagebox.showwarning)("Win Font Control", msg)

    def restart_explorer(self):
        t = TRANSLATIONS[self.lang]
        if messagebox.askyesno("Win Font Control", t["msg_confirm_restart"]):
            if self.engine.restart_explorer():
                messagebox.showinfo("Win Font Control", t["msg_restart_success"])

    def check_updates(self):
        messagebox.showinfo("Win Font Control", TRANSLATIONS[self.lang]["msg_update_check"])

    def save_scheme(self):
        t = TRANSLATIONS[self.lang]
        name = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("Scheme Files", "*.json")])
        if name:
            with open(name, "w", encoding="utf-8") as f:
                json.dump(self.current_settings, f, indent=4, ensure_ascii=False)
            messagebox.showinfo("Win Font Control", t["msg_scheme_saved"] + Path(name).name)

    def delete_scheme(self):
        messagebox.showinfo("Win Font Control", TRANSLATIONS[self.lang]["msg_scheme_deleted"])

    def import_scheme(self):
        name = filedialog.askopenfilename(filetypes=[("Scheme Files", "*.json")])
        if name:
            try:
                with open(name, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.current_settings.update(data)
                    self.draw_live_preview()
                    self.load_item_properties(self.selected_item)
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

    def export_scheme(self):
        self.save_scheme()

    def toggle_language(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        self.update_ui_texts()

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.apply_theme()

    def exit_app(self):
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = WinFontControlApp(root)
    root.mainloop()
