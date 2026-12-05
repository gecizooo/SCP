"""SCP Entitásarchívum – Kivy asztali admin felület.

Indítás:
    python3 admin.py

A felület a data/scps.json fájlt szerkeszti, mentéskor biztonsági
másolatot készít, majd lefuttatja a build.py generátort.
"""

from __future__ import annotations

import os
import webbrowser
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, ColorProperty, NumericProperty
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

import admin_model as model

# --------------------------------------------------------------------------- #
# Megjelenés
# --------------------------------------------------------------------------- #

BG = "#08090b"
BG_DEEP = "#050607"
PANEL = "#101318"
PANEL_ALT = "#151920"
INK = "#ece8df"
INK_SOFT = "#d6d2ca"
MUTED = "#9b9d9f"
FAINT = "#7b8086"
LINE = "#24272d"
LINE_STRONG = "#343941"
RED = "#e2473c"
RED_BRIGHT = "#ff6b5e"
RED_DIM = "#2a1414"
GOLD = "#c9aa70"
GOLD_DIM = "#26200f"
GREEN = "#7bd69a"
GREEN_DIM = "#10241a"

FONT_BODY = "Roboto"
FONT_MONO = "Roboto"


def _existing(*paths: str) -> str | None:
    for path in paths:
        if path and os.path.exists(path):
            return path
    return None


def register_fonts() -> None:
    """Rendszerbetűtípus, ha van; különben a Kivy beépített Robotoja."""
    global FONT_BODY, FONT_MONO

    sans_regular = _existing(
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ) or "Roboto-Regular.ttf"
    sans_bold = _existing(
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ) or "Roboto-Bold.ttf"
    mono_regular = _existing(
        "/usr/share/fonts/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ) or "RobotoMono-Regular.ttf"
    mono_bold = _existing(
        "/usr/share/fonts/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ) or mono_regular

    try:
        LabelBase.register("SCPBody", sans_regular, sans_bold)
        FONT_BODY = "SCPBody"
    except Exception:
        FONT_BODY = "Roboto"
    try:
        LabelBase.register("SCPMono", mono_regular, mono_bold)
        FONT_MONO = "SCPMono"
    except Exception:
        FONT_MONO = "Roboto"


def hexc(value: str, alpha: float = 1.0) -> list[float]:
    color = get_color_from_hex(value)
    if len(color) == 3:
        color.append(1.0)
    color[3] = alpha
    return color


def label(
    text: str = "",
    *,
    size: float = 14,
    color: str = INK,
    bold: bool = False,
    font_name: str | None = None,
    **kwargs,
) -> Label:
    widget = Label(
        text=text,
        font_size=sp(size),
        color=hexc(color),
        bold=bold,
        font_name=font_name or FONT_BODY,
        **kwargs,
    )
    widget.bind(width=lambda inst, width: setattr(inst, "text_size", (width, None)))
    return widget


def mono(text: str = "", **kwargs) -> Label:
    kwargs.setdefault("bold", False)
    return label(text, font_name=FONT_MONO, **kwargs)


def spacer(height: float = 12) -> Widget:
    return Widget(size_hint=(1, None), height=dp(height))


def hline(color: str = LINE, alpha: float = 1.0, height: float = 1) -> Widget:
    widget = Widget(size_hint_y=None, height=dp(max(1, height)))
    with widget.canvas:
        Color(*hexc(color, alpha))
        widget._line = Line(points=[], width=1)
    widget.bind(
        pos=lambda inst, _: setattr(
            inst._line,
            "points",
            [inst.x, inst.center_y, inst.right, inst.center_y],
        ),
        size=lambda inst, _: setattr(
            inst._line,
            "points",
            [inst.x, inst.center_y, inst.right, inst.center_y],
        ),
    )
    return widget


def make_text_input(
    *,
    hint: str = "",
    text: str = "",
    multiline: bool = False,
    font_size: float = 14,
    mono_font: bool = False,
) -> TextInput:
    return TextInput(
        text=text,
        hint_text=hint,
        multiline=multiline,
        write_tab=False,
        background_normal="",
        background_active="",
        background_color=(0, 0, 0, 0),
        foreground_color=hexc(INK),
        hint_text_color=hexc(FAINT),
        cursor_color=hexc(RED_BRIGHT),
        selection_color=hexc(RED, 0.28),
        padding=(dp(12), dp(10)),
        font_size=sp(font_size),
        font_name=FONT_MONO if mono_font else FONT_BODY,
        size_hint=(1, 1),
    )


# --------------------------------------------------------------------------- #
# Alap widgetek
# --------------------------------------------------------------------------- #


class Card(BoxLayout):
    bg_color = ColorProperty(hexc(PANEL))
    border_color = ColorProperty(hexc(LINE))
    radius = NumericProperty(dp(4))

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", dp(18))
        kwargs.setdefault("spacing", dp(10))
        super().__init__(**kwargs)
        with self.canvas.before:
            self._bg_instr = Color(*self.bg_color)
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self.radius]
            )
            self._border_instr = Color(*self.border_color)
            self._border_line = Line(
                rounded_rectangle=(
                    self.x,
                    self.y,
                    self.width,
                    self.height,
                    self.radius,
                ),
                width=1,
            )
        self.bind(
            pos=self._sync_canvas,
            size=self._sync_canvas,
            bg_color=self._sync_colors,
            border_color=self._sync_colors,
            radius=self._sync_canvas,
        )

    def _sync_canvas(self, *_args) -> None:
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._bg_rect.radius = [self.radius]
        self._border_line.rounded_rectangle = (
            self.x,
            self.y,
            self.width,
            self.height,
            self.radius,
        )

    def _sync_colors(self, *_args) -> None:
        self._bg_instr.rgba = self.bg_color
        self._border_instr.rgba = self.border_color


class InputBox(BoxLayout):
    focused_color = ColorProperty(hexc(RED))
    border_color = ColorProperty(hexc(LINE_STRONG))
    bg_color = ColorProperty(hexc(PANEL_ALT))
    radius = NumericProperty(dp(4))

    def __init__(self, text_input: TextInput, **kwargs):
        kwargs.setdefault("padding", (dp(1), dp(1)))
        super().__init__(orientation="vertical", **kwargs)
        self.text_input = text_input
        self.add_widget(text_input)
        with self.canvas.before:
            self._bg_instr = Color(*self.bg_color)
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self.radius]
            )
            self._border_instr = Color(*self.border_color)
            self._border = Line(
                rounded_rectangle=(
                    self.x,
                    self.y,
                    self.width,
                    self.height,
                    self.radius,
                ),
                width=1.2,
            )
        self.bind(pos=self._sync_canvas, size=self._sync_canvas)
        text_input.bind(focus=self._on_focus)

    def _on_focus(self, _input, focused: bool) -> None:
        self._border_instr.rgba = self.focused_color if focused else self.border_color

    def _sync_canvas(self, *_args) -> None:
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._rect.radius = [self.radius]
        self._border.rounded_rectangle = (
            self.x,
            self.y,
            self.width,
            self.height,
            self.radius,
        )


class AppButton(Button):
    variant = "secondary"
    bg_color = ColorProperty(hexc(PANEL_ALT))
    fg_color = ColorProperty(hexc(INK))
    border_color = ColorProperty(hexc(LINE_STRONG))
    radius = NumericProperty(dp(4))

    _PALETTES = {
        "primary": (RED, "#ffffff", None),
        "secondary": (PANEL_ALT, INK, LINE_STRONG),
        "ghost": (PANEL, MUTED, None),
        "danger": (RED_DIM, RED_BRIGHT, RED),
        "success": (GREEN_DIM, GREEN, GREEN),
    }

    def __init__(self, text: str = "", variant: str = "secondary", **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("height", dp(38))
        kwargs.setdefault("width", dp(120))
        kwargs.setdefault("font_size", sp(10.5))
        kwargs.setdefault("font_name", FONT_MONO)
        kwargs.setdefault("bold", True)
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("padding", (dp(10), 0))
        kwargs.setdefault("halign", "center")
        kwargs.setdefault("valign", "middle")
        super().__init__(text=text, **kwargs)
        self.variant = variant
        with self.canvas.before:
            self._bg_instr = Color(*self.bg_color)
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self.radius]
            )
            self._border_instr = Color(*self.border_color)
            self._border = Line(
                rounded_rectangle=(
                    self.x,
                    self.y,
                    self.width,
                    self.height,
                    self.radius,
                ),
                width=1,
            )
        self.bind(
            pos=self._sync_canvas,
            size=self._sync_canvas,
            state=self._sync_colors,
            disabled=self._sync_colors,
        )
        self._apply_variant()

    def _apply_variant(self, *_args) -> None:
        bg, fg, border = self._PALETTES.get(
            self.variant, self._PALETTES["secondary"]
        )
        self.bg_color = hexc(bg, 0.0 if self.variant == "ghost" else 1.0)
        self.fg_color = hexc(fg)
        self.border_color = hexc(border) if border else [0, 0, 0, 0]
        self.color = self.fg_color
        self._bg_instr.rgba = self.bg_color
        self._border_instr.rgba = self.border_color

    def _sync_canvas(self, *_args) -> None:
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._rect.radius = [self.radius]
        self._border.rounded_rectangle = (
            self.x,
            self.y,
            self.width,
            self.height,
            self.radius,
        )

    def _sync_colors(self, *_args) -> None:
        if self.disabled:
            self._bg_instr.rgba = hexc(LINE, 0.45)
            self._border_instr.rgba = [0, 0, 0, 0]
            self.color = hexc(FAINT)
            return
        base = list(self.bg_color)
        if self.state == "down" and base[3] > 0:
            base = [max(0.0, channel * 0.82) for channel in base[:3]] + [base[3]]
        self._bg_instr.rgba = base
        self._border_instr.rgba = self.border_color
        self.color = self.fg_color


class Field(BoxLayout):
    def __init__(
        self,
        caption: str,
        *,
        hint: str = "",
        text: str = "",
        multiline: bool = False,
        input_height: float = 42,
        font_size: float = 14,
        mono_font: bool = False,
        **kwargs,
    ):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(input_height + 22))
        super().__init__(orientation="vertical", spacing=dp(4), **kwargs)
        self.caption = mono(
            caption.upper(),
            size=9,
            color=MUTED,
            bold=True,
            size_hint_y=None,
            height=dp(14),
        )
        self.text_input = make_text_input(
            hint=hint,
            text=text,
            multiline=multiline,
            font_size=font_size,
            mono_font=mono_font,
        )
        self.box = InputBox(
            self.text_input, size_hint_y=None, height=dp(input_height)
        )
        self.add_widget(self.caption)
        self.add_widget(self.box)


class ListRow(ButtonBehavior, BoxLayout):
    active = BooleanProperty(False)

    def __init__(
        self,
        entry: dict[str, Any],
        *,
        on_click: Callable[[str], None] | None = None,
        active: bool = False,
        **kwargs,
    ):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(60))
        kwargs.setdefault("padding", (dp(12), dp(8)))
        kwargs.setdefault("spacing", dp(10))
        super().__init__(**kwargs)
        self.sid = str(entry.get("id", ""))
        self._on_click = on_click

        stats = model.entry_stats(entry)
        self.id_label = mono(
            f"SCP-{self.sid}",
            size=10.5,
            color=RED_BRIGHT,
            bold=True,
            size_hint_x=None,
            width=dp(58),
        )
        body = BoxLayout(orientation="vertical", spacing=dp(1))
        self.title_label = label(
            str(entry.get("title", "")),
            size=12.5,
            color=INK,
            bold=True,
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height=dp(22),
        )
        self.meta_label = mono(
            f"{stats['bullets']} FELSOROLÁS · {stats['references']} HIVATKOZÁS",
            size=8,
            color=FAINT,
            size_hint_y=None,
            height=dp(14),
        )
        body.add_widget(self.title_label)
        body.add_widget(self.meta_label)
        self.add_widget(self.id_label)
        self.add_widget(body)

        with self.canvas.before:
            self._bg_instr = Color(*hexc(PANEL_ALT, 0.0))
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(3)]
            )
            self._bar_instr = Color(*hexc(RED, 0.0))
            self._bar_rect = RoundedRectangle(
                pos=self.pos, size=(dp(3), dp(10)), radius=[dp(2)]
            )
        self.bind(pos=self._sync_canvas, size=self._sync_canvas, active=self._sync_colors)
        self.active = active
        self.bind(on_release=self._handle_release)
        self._sync_colors()

    def _handle_release(self, *_args) -> None:
        if self._on_click:
            self._on_click(self.sid)

    def _sync_canvas(self, *_args) -> None:
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
        self._bar_rect.pos = (self.x + dp(4), self.y + dp(10))
        self._bar_rect.size = (dp(3), max(dp(4), self.height - dp(20)))

    def _sync_colors(self, *_args) -> None:
        if self.active:
            self._bg_instr.rgba = hexc(PANEL_ALT, 1.0)
            self._bar_instr.rgba = hexc(RED, 1.0)
            self.title_label.color = hexc(INK)
            self.meta_label.color = hexc(MUTED)
        else:
            self._bg_instr.rgba = hexc(PANEL_ALT, 0.0)
            self._bar_instr.rgba = hexc(RED, 0.0)
            self.title_label.color = hexc(INK_SOFT)
            self.meta_label.color = hexc(FAINT)


# --------------------------------------------------------------------------- #
# Dialógusok
# --------------------------------------------------------------------------- #


class BaseDialog(ModalView):
    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (1, 1))
        kwargs.setdefault("background", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("auto_dismiss", False)
        super().__init__(**kwargs)
        with self.canvas.before:
            self._dim_instr = Color(0, 0, 0, 0.58)
            self._dim_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
        self.bind(pos=self._sync_dim, size=self._sync_dim)

    def _sync_dim(self, *_args) -> None:
        self._dim_rect.pos = self.pos
        self._dim_rect.size = self.size


class ActionDialog(BaseDialog):
    """Többgombos megerősítő ablak (Mentés / Elvetés / Mégse stb.)."""

    def __init__(
        self,
        title: str,
        message: str,
        *,
        actions: list[tuple[str, str, Callable[[], None] | None]],
        **kwargs,
    ):
        super().__init__(**kwargs)
        card = Card(
            size_hint=(None, None),
            width=dp(580),
            height=dp(264),
            padding=dp(24),
            spacing=dp(12),
        )
        card.add_widget(
            label(title, size=19, bold=True, size_hint_y=None, height=dp(28))
        )
        message_label = label(
            message,
            size=12.5,
            color=MUTED,
            text_size=(dp(530), None),
            size_hint_y=None,
            height=dp(92),
            valign="top",
        )
        card.add_widget(message_label)
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        row.add_widget(Widget())
        for text, variant, callback in actions:
            button = AppButton(text, variant=variant, width=dp(132), height=dp(38))
            button.bind(
                on_release=lambda _btn, action=callback: self._run(action)
            )
            row.add_widget(button)
        card.add_widget(row)
        self.add_widget(card)

    def _run(self, action: Callable[[], None] | None) -> None:
        self.dismiss()
        if action:
            action()


class MessageDialog(BaseDialog):
    def __init__(
        self,
        title: str,
        message: str,
        *,
        button_text: str = "RENDBEN",
        danger: bool = False,
        on_close: Callable[[], None] | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self._on_close = on_close
        card = Card(
            size_hint=(None, None),
            width=dp(620),
            height=dp(340),
            padding=dp(24),
            spacing=dp(12),
        )
        card.add_widget(
            label(
                title,
                size=19,
                bold=True,
                color=RED_BRIGHT if danger else INK,
                size_hint_y=None,
                height=dp(28),
            )
        )
        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(2),
            bar_color=hexc(RED, 0.5),
            bar_inactive_color=hexc(LINE),
        )
        message_label = label(
            message,
            size=12.5,
            color=MUTED if not danger else INK_SOFT,
            valign="top",
            size_hint_y=None,
        )
        message_label.bind(
            texture_size=lambda inst, size: setattr(inst, "height", max(dp(40), size[1]))
        )
        scroll.bind(
            width=lambda inst, width: setattr(message_label, "width", width - dp(8))
        )
        scroll.add_widget(message_label)
        card.add_widget(scroll)
        button = AppButton(
            button_text,
            variant="danger" if danger else "primary",
            width=dp(150),
        )
        button.bind(on_release=lambda *_: self._finish())
        row = BoxLayout(size_hint_y=None, height=dp(44))
        row.add_widget(Widget())
        row.add_widget(button)
        card.add_widget(row)
        self.add_widget(card)

    def _finish(self) -> None:
        self.dismiss()
        if self._on_close:
            self._on_close()


class ConfirmDialog(ActionDialog):
    def __init__(
        self,
        title: str,
        message: str,
        *,
        confirm_text: str = "TÖRLÉS",
        cancel_text: str = "MÉGSE",
        danger: bool = True,
        on_confirm: Callable[[], None] | None = None,
        **kwargs,
    ):
        super().__init__(
            title,
            message,
            actions=[
                (cancel_text, "ghost", None),
                (confirm_text, "danger" if danger else "primary", on_confirm),
            ],
            **kwargs,
        )


# --------------------------------------------------------------------------- #
# Toast
# --------------------------------------------------------------------------- #


class Toast(Label):
    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("height", dp(42))
        kwargs.setdefault("font_size", sp(12))
        kwargs.setdefault("font_name", FONT_BODY)
        kwargs.setdefault("bold", True)
        kwargs.setdefault("color", hexc(INK))
        kwargs.setdefault("halign", "center")
        kwargs.setdefault("valign", "middle")
        kwargs.setdefault("opacity", 0)
        super().__init__(**kwargs)
        self._hide_event = None
        with self.canvas.before:
            self._bg_instr = Color(*hexc(PANEL, 0.97))
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(4)]
            )
            self._border_instr = Color(*hexc(RED, 0.6))
            self._border = Line(
                rounded_rectangle=(
                    self.x,
                    self.y,
                    self.width,
                    self.height,
                    dp(4),
                ),
                width=1,
            )
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_args) -> None:
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._border.rounded_rectangle = (
            self.x,
            self.y,
            self.width,
            self.height,
            dp(4),
        )

    def show(self, message: str, duration: float = 2.4) -> None:
        Animation.cancel_all(self, "opacity")
        self.text = message
        self.opacity = 0
        Clock.schedule_once(self._resize, 0)
        Animation(opacity=1, d=0.18).start(self)
        if self._hide_event:
            self._hide_event.cancel()
        self._hide_event = Clock.schedule_once(
            lambda _dt: Animation(opacity=0, d=0.35).start(self), duration
        )

    def _resize(self, *_args) -> None:
        self.text_size = (None, None)
        self.width = min(max(dp(180), self.texture_size[0] + dp(52)), dp(620))
        self.text_size = (self.width - dp(30), None)
        if self.parent:
            self.x = self.parent.center_x - self.width / 2
            self.y = dp(44)


# --------------------------------------------------------------------------- #
# Admin alkalmazás
# --------------------------------------------------------------------------- #


class AdminApp(App):
    title = "SCP Entitásarchívum – Admin"

    def build(self):
        register_fonts()
        try:
            Window.clearcolor = hexc(BG)
        except Exception:
            pass
        try:
            screen_width, screen_height = Window.system_size
        except Exception:
            screen_width, screen_height = (1280, 820)
        width = min(1280, max(1100, int(screen_width) - 80))
        height = min(820, max(720, int(screen_height) - 100))
        try:
            Window.size = (width, height)
            Window.left = max(0, (int(screen_width) - width) // 2)
            Window.top = max(0, (int(screen_height) - height) // 2)
        except Exception:
            pass

        self.data_file = Path(
            os.environ.get("SCP_ADMIN_DATA") or model.DATA_FILE
        )
        self.site: dict[str, Any] = {
            "meta": dict(model.DEFAULT_META),
            "scps": [],
        }
        self.load_error: str | None = None
        try:
            self.site = model.load_site(self.data_file)
        except model.SiteError as exc:
            self.load_error = str(exc)

        self.current_id: str | None = None
        self.is_new = False
        self.draft: dict[str, Any] | None = None
        self.dirty = False
        self._syncing = False
        self._closing = False
        self._dialog_count = 0
        self.last_saved: datetime | None = None

        root = FloatLayout()
        shell = BoxLayout(orientation="vertical")
        shell.add_widget(self._build_topbar())

        body = BoxLayout(orientation="horizontal")
        body.add_widget(self._build_sidebar())
        self.editor_host = BoxLayout(orientation="vertical")
        self.editor_view = self._build_editor()
        self.empty_view = self._build_empty()
        self.editor_host.add_widget(self.empty_view)
        body.add_widget(self.editor_host)
        shell.add_widget(body)
        shell.add_widget(self._build_statusbar())

        root.add_widget(shell)
        self.toast = Toast()
        root.add_widget(self.toast)
        root.bind(size=self._position_toast, pos=self._position_toast)
        self._root = root

        self._refresh_list()
        self._refresh_status()
        if self.site["scps"]:
            self.load_entry(self.site["scps"][0]["id"])
        else:
            self._show_editor(False)

        Window.bind(
            on_key_down=self._on_key_down,
            on_request_close=self._on_request_close,
        )
        return root

    def on_start(self):
        self._position_toast()
        if self.load_error:
            Clock.schedule_once(
                lambda _dt: self.show_error(
                    "Az adatfájl betöltése nem sikerült",
                    self.load_error
                    + "\n\nA szerkesztés addig le van tiltva, amíg a fájl hibát nem "
                    "tartalmaz. A mentés nem írja felül a hibás adatfájlt.",
                ),
                0.2,
            )
        if os.environ.get("SCP_ADMIN_SMOKE") == "1":
            Clock.schedule_once(lambda _dt: self.stop(), 1.2)

    def _position_toast(self, *_args) -> None:
        toast = getattr(self, "toast", None)
        root = getattr(self, "_root", None)
        if not toast or not root:
            return
        toast.x = root.center_x - toast.width / 2
        toast.y = dp(44)

    # ------------------------------------------------------------------ #
    # Felépítés
    # ------------------------------------------------------------------ #

    def _build_topbar(self) -> Card:
        bar = Card(
            size_hint_y=None,
            height=dp(68),
            radius=0,
            padding=(dp(18), dp(10)),
            spacing=dp(12),
            bg_color=hexc(PANEL),
            border_color=hexc(LINE),
        )
        row = BoxLayout(spacing=dp(12))
        mark = Card(
            size_hint=(None, None),
            width=dp(50),
            height=dp(42),
            padding=0,
            spacing=0,
            radius=dp(4),
            bg_color=hexc(RED),
            border_color=[0, 0, 0, 0],
        )
        mark.add_widget(
            mono(
                "SCP",
                size=14,
                color="#ffffff",
                bold=True,
                halign="center",
            )
        )
        row.add_widget(mark)

        brand = BoxLayout(orientation="vertical", spacing=dp(1))
        brand.add_widget(
            mono(
                "ENTITÁS-ARCHÍVUM",
                size=13,
                color=INK,
                bold=True,
                size_hint_y=None,
                height=dp(20),
            )
        )
        brand.add_widget(
            mono(
                "ADMINISZTRÁCIÓ",
                size=8.5,
                color=RED_BRIGHT,
                bold=True,
                size_hint_y=None,
                height=dp(14),
            )
        )
        row.add_widget(brand)

        online = Card(
            size_hint=(None, None),
            width=dp(94),
            height=dp(26),
            padding=(dp(8), 0),
            spacing=0,
            radius=dp(13),
            bg_color=hexc(GREEN_DIM),
            border_color=hexc(GREEN, 0.35),
        )
        online.add_widget(
            mono(
                "● ONLINE",
                size=9,
                color=GREEN,
                bold=True,
                halign="center",
            )
        )
        row.add_widget(Widget())
        online_anchor = AnchorLayout(
            anchor_x="right", anchor_y="center", size_hint_x=None, width=dp(94)
        )
        online_anchor.add_widget(online)
        row.add_widget(online_anchor)

        new_button = AppButton("ÚJ SCP", variant="secondary", width=dp(96))
        new_button.bind(on_release=lambda *_: self.new_entry())
        rebuild_button = AppButton(
            "ÚJRAGENERÁLÁS", variant="ghost", width=dp(134)
        )
        rebuild_button.bind(on_release=lambda *_: self.rebuild())
        self.save_button = AppButton("MENTÉS", variant="primary", width=dp(104))
        self.save_button.bind(on_release=lambda *_: self.save())
        row.add_widget(new_button)
        row.add_widget(rebuild_button)
        row.add_widget(self.save_button)

        bar.add_widget(row)
        return bar

    def _build_sidebar(self) -> Card:
        sidebar = Card(
            size_hint_x=None,
            width=dp(338),
            radius=0,
            padding=(dp(16), dp(14)),
            spacing=dp(10),
            bg_color=hexc(PANEL),
            border_color=hexc(LINE),
        )
        head = BoxLayout(size_hint_y=None, height=dp(18), spacing=dp(8))
        head.add_widget(
            mono(
                "ARCHÍVUM",
                size=9.5,
                color=RED_BRIGHT,
                bold=True,
                size_hint_x=1,
            )
        )
        self.sidebar_count = mono(
            "0 / 0",
            size=9,
            color=MUTED,
            size_hint_x=None,
            width=dp(76),
            halign="right",
        )
        head.add_widget(self.sidebar_count)
        sidebar.add_widget(head)

        self.search_input = make_text_input(
            hint="Keresés azonosítóra, címre, szövegre…",
            font_size=12,
        )
        self.search_input.bind(text=lambda _inst, _value: self._refresh_list())
        search_box = InputBox(self.search_input, size_hint_y=None, height=dp(42))
        sidebar.add_widget(search_box)

        self.list_scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(2),
            bar_color=hexc(RED, 0.55),
            bar_inactive_color=hexc(LINE),
            scroll_type=["bars", "content"],
        )
        self.list_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            size_hint_x=1,
            spacing=dp(3),
        )
        self.list_box.bind(
            minimum_height=lambda inst, value: setattr(inst, "height", value)
        )
        self.list_scroll.add_widget(self.list_box)
        sidebar.add_widget(self.list_scroll)

        sidebar.add_widget(hline())
        footer = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(8))
        self.sidebar_footer = mono(
            "SCP-000 – SCP-000",
            size=8.5,
            color=FAINT,
            size_hint_x=1,
        )
        footer.add_widget(self.sidebar_footer)
        footer.add_widget(
            mono(
                "v1.0",
                size=8.5,
                color=FAINT,
                size_hint_x=None,
                width=dp(34),
                halign="right",
            )
        )
        sidebar.add_widget(footer)
        return sidebar

    def _section_header(self, title: str, note: str = "") -> BoxLayout:
        row = BoxLayout(size_hint_y=None, height=dp(18), spacing=dp(8))
        row.add_widget(
            mono(
                title.upper(),
                size=9.5,
                color=RED_BRIGHT,
                bold=True,
                size_hint_x=1,
            )
        )
        if note:
            row.add_widget(
                mono(
                    note.upper(),
                    size=8,
                    color=FAINT,
                    size_hint_x=None,
                    width=dp(280),
                    halign="right",
                )
            )
        return row

    def _build_editor(self) -> BoxLayout:
        editor = BoxLayout(orientation="vertical", spacing=dp(10))

        header = Card(
            size_hint_y=None,
            height=dp(116),
            padding=(dp(20), dp(14)),
            spacing=dp(6),
            bg_color=hexc(PANEL),
            border_color=hexc(LINE),
        )
        header_row = BoxLayout(spacing=dp(12))
        head_left = BoxLayout(orientation="vertical", spacing=dp(2))
        id_row = BoxLayout(size_hint_y=None, height=dp(26), spacing=dp(10))
        self.editor_id = mono(
            "SCP-000",
            size=18,
            color=RED_BRIGHT,
            bold=True,
            size_hint_x=None,
            width=dp(112),
        )
        self.editor_series = mono(
            "",
            size=9,
            color=GOLD,
            bold=True,
            size_hint_x=None,
            width=dp(160),
        )
        id_row.add_widget(self.editor_id)
        id_row.add_widget(self.editor_series)
        head_left.add_widget(id_row)
        self.editor_title = label(
            "",
            size=20,
            color=INK,
            bold=True,
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height=dp(28),
        )
        head_left.add_widget(self.editor_title)
        self.editor_meta = mono(
            "",
            size=8.5,
            color=MUTED,
            size_hint_y=None,
            height=dp(14),
        )
        head_left.add_widget(self.editor_meta)
        header_row.add_widget(head_left)

        actions_anchor = AnchorLayout(
            anchor_x="right", anchor_y="center", size_hint_x=None, width=dp(440)
        )
        actions = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        self.dirty_chip = Card(
            size_hint=(None, None),
            width=dp(112),
            height=dp(38),
            padding=(dp(8), 0),
            spacing=0,
            radius=dp(19),
            bg_color=hexc(GREEN_DIM),
            border_color=hexc(GREEN, 0.3),
        )
        self.dirty_label = mono(
            "MENTVE",
            size=8.5,
            color=GREEN,
            bold=True,
            halign="center",
        )
        self.dirty_chip.add_widget(self.dirty_label)
        actions.add_widget(self.dirty_chip)

        template_button = AppButton("SABLON", variant="secondary", width=dp(86))
        template_button.bind(on_release=lambda *_: self.apply_template())
        delete_button = AppButton("TÖRLÉS", variant="danger", width=dp(86))
        delete_button.bind(on_release=lambda *_: self.delete_current())
        preview_button = AppButton("ELŐNÉZET", variant="secondary", width=dp(102))
        preview_button.bind(on_release=lambda *_: self.open_preview())
        actions.add_widget(template_button)
        actions.add_widget(delete_button)
        actions.add_widget(preview_button)
        actions_anchor.add_widget(actions)
        header_row.add_widget(actions_anchor)
        header.add_widget(header_row)
        editor.add_widget(header)

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(2),
            bar_color=hexc(RED, 0.55),
            bar_inactive_color=hexc(LINE),
            scroll_type=["bars", "content"],
        )
        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            size_hint_x=1,
            padding=(dp(18), dp(14)),
            spacing=dp(12),
        )
        content.bind(
            minimum_height=lambda inst, value: setattr(inst, "height", value)
        )

        # Alapadatok
        basic = Card(
            size_hint_y=None,
            height=dp(128),
            padding=(dp(18), dp(14)),
            spacing=dp(8),
        )
        basic.add_widget(self._section_header("Alapadatok", "Azonosító és cím"))
        fields = BoxLayout(size_hint_y=None, height=dp(64), spacing=dp(14))
        self.id_field = Field(
            "Azonosító",
            hint="pl. 042 vagy 1000",
            input_height=42,
            font_size=13,
            mono_font=True,
            size_hint_x=None,
            width=dp(150),
        )
        self.title_field = Field(
            "Cím",
            hint="Az entitás dokumentumcíme",
            input_height=42,
            font_size=14,
        )
        fields.add_widget(self.id_field)
        fields.add_widget(self.title_field)
        basic.add_widget(fields)
        content.add_widget(basic)

        # Leírás
        description = Card(
            size_hint_y=None,
            height=dp(250),
            padding=(dp(18), dp(14)),
            spacing=dp(8),
        )
        description.add_widget(
            self._section_header("Leírás", "Rövid összefoglaló")
        )
        self.description_field = Field(
            "Leíró szöveg",
            hint="Az entitás rövid bemutatása…",
            multiline=True,
            input_height=170,
            font_size=13,
        )
        description.add_widget(self.description_field)
        content.add_widget(description)

        # Felsorolások
        bullets = Card(
            size_hint_y=None,
            height=dp(292),
            padding=(dp(18), dp(14)),
            spacing=dp(8),
        )
        bullets.add_widget(
            self._section_header(
                "Felsorolások", "Soronként egy felsoroláspont"
            )
        )
        self.bullets_field = Field(
            "Felsoroláspontok",
            hint="Tárolási eljárás: …\nMegjelenés: …\nViselkedés: …",
            multiline=True,
            input_height=210,
            font_size=13,
        )
        bullets.add_widget(self.bullets_field)
        content.add_widget(bullets)

        # Előnézet
        preview = Card(
            size_hint_y=None,
            height=dp(174),
            padding=(dp(18), dp(14)),
            spacing=dp(8),
        )
        preview.add_widget(
            self._section_header("Előnézet", "Így jelenik meg a főoldalon")
        )
        preview_card = Card(
            size_hint_y=None,
            height=dp(112),
            padding=(dp(14), dp(10)),
            spacing=dp(2),
            bg_color=hexc(PANEL_ALT),
            border_color=hexc(LINE_STRONG),
        )
        top = BoxLayout(size_hint_y=None, height=dp(16), spacing=dp(8))
        self.preview_id = mono(
            "SCP-000",
            size=9,
            color=RED_BRIGHT,
            bold=True,
            size_hint_x=None,
            width=dp(60),
        )
        self.preview_series = mono(
            "",
            size=8,
            color=GOLD,
            size_hint_x=None,
            width=dp(130),
        )
        top.add_widget(self.preview_id)
        top.add_widget(self.preview_series)
        top.add_widget(Widget())
        preview_card.add_widget(top)
        self.preview_title = label(
            "",
            size=14,
            color=INK,
            bold=True,
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height=dp(20),
        )
        preview_card.add_widget(self.preview_title)
        self.preview_excerpt = label(
            "",
            size=10.5,
            color=MUTED,
            size_hint_y=None,
            height=dp(42),
            valign="top",
        )
        preview_card.add_widget(self.preview_excerpt)
        self.preview_cta = mono(
            "DOKUMENTUM MEGNYITÁSA →",
            size=8,
            color=RED_BRIGHT,
            bold=True,
            size_hint_y=None,
            height=dp(12),
        )
        preview_card.add_widget(self.preview_cta)
        preview.add_widget(preview_card)
        content.add_widget(preview)

        self.id_input = self.id_field.text_input
        self.title_input = self.title_field.text_input
        self.description_input = self.description_field.text_input
        self.bullets_input = self.bullets_field.text_input
        self.id_input.bind(text=self._on_id_changed)
        self.title_input.bind(text=self._on_field_changed)
        self.description_input.bind(text=self._on_field_changed)
        self.bullets_input.bind(text=self._on_field_changed)

        bottom = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        bottom.add_widget(Widget())
        revert_button = AppButton(
            "VISSZAVONÁS", variant="secondary", width=dp(130)
        )
        revert_button.bind(on_release=lambda *_: self.revert_current())
        save_button = AppButton("MENTÉS", variant="primary", width=dp(130))
        save_button.bind(on_release=lambda *_: self.save())
        bottom.add_widget(revert_button)
        bottom.add_widget(save_button)
        content.add_widget(bottom)

        scroll.add_widget(content)
        editor.add_widget(scroll)
        return editor

    def _build_empty(self) -> AnchorLayout:
        anchor = AnchorLayout(anchor_x="center", anchor_y="center")
        card = Card(
            size_hint=(None, None),
            width=dp(560),
            height=dp(310),
            padding=dp(30),
            spacing=dp(12),
            bg_color=hexc(PANEL),
            border_color=hexc(LINE),
        )
        card.add_widget(
            mono(
                "SCP // ARCHÍVUM",
                size=10,
                color=RED_BRIGHT,
                bold=True,
                halign="center",
                size_hint_y=None,
                height=dp(18),
            )
        )
        card.add_widget(
            label(
                "Válassz dokumentumot",
                size=27,
                bold=True,
                halign="center",
                size_hint_y=None,
                height=dp(38),
            )
        )
        card.add_widget(
            label(
                "Az archívum bal oldali listájából választhatsz, vagy "
                "létrehozhatsz egy újat a beépített SCP-cikk sablonnal.",
                size=12.5,
                color=MUTED,
                halign="center",
                valign="top",
                size_hint_y=None,
                height=dp(56),
            )
        )
        card.add_widget(Widget())
        row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(10))
        row.add_widget(Widget())
        rebuild_button = AppButton(
            "ÚJRAGENERÁLÁS", variant="secondary", width=dp(140)
        )
        rebuild_button.bind(on_release=lambda *_: self.rebuild())
        new_button = AppButton("ÚJ SCP SABLONNAL", variant="primary", width=dp(180))
        new_button.bind(on_release=lambda *_: self.new_entry())
        row.add_widget(rebuild_button)
        row.add_widget(new_button)
        row.add_widget(Widget())
        card.add_widget(row)
        anchor.add_widget(card)
        return anchor

    def _build_statusbar(self) -> Card:
        bar = Card(
            size_hint_y=None,
            height=dp(30),
            radius=0,
            padding=(dp(18), 0),
            spacing=dp(10),
            bg_color=hexc(BG_DEEP),
            border_color=hexc(LINE),
        )
        row = BoxLayout(spacing=dp(10))
        self.status_left = mono(
            "ADAT: data/scps.json",
            size=8.5,
            color=FAINT,
            size_hint_x=1,
        )
        self.build_status = mono(
            "GENERÁLÁS: –",
            size=8.5,
            color=FAINT,
            size_hint_x=None,
            width=dp(230),
            halign="right",
        )
        row.add_widget(self.status_left)
        row.add_widget(self.build_status)
        bar.add_widget(row)
        return bar

    # ------------------------------------------------------------------ #
    # Lista és szerkesztő állapot
    # ------------------------------------------------------------------ #

    def _refresh_list(self) -> None:
        self.list_box.clear_widgets()
        self._rows: dict[str, ListRow] = {}
        query = model.fold(self.search_input.text)
        shown = 0
        for entry in self.site["scps"]:
            if query and query not in model.search_blob(entry):
                continue
            row = ListRow(
                entry,
                on_click=self.select_entry,
                active=(
                    not self.is_new and entry["id"] == self.current_id
                ),
            )
            self.list_box.add_widget(row)
            self._rows[entry["id"]] = row
            shown += 1

        if shown == 0:
            self.list_box.add_widget(
                label(
                    "Nincs találat.",
                    size=11,
                    color=FAINT,
                    halign="center",
                    size_hint_y=None,
                    height=dp(40),
                )
            )

        total = len(self.site["scps"])
        self.sidebar_count.text = f"{shown} / {total}"
        if total:
            self.sidebar_footer.text = (
                f"SCP-{self.site['scps'][0]['id']} – "
                f"SCP-{self.site['scps'][-1]['id']} · {total} DOKUMENTUM"
            )
        else:
            self.sidebar_footer.text = "ÜRES ARCHÍVUM"

    def _set_active_row(self) -> None:
        for sid, row in getattr(self, "_rows", {}).items():
            row.active = (not self.is_new and sid == self.current_id)

    def _load_entry(self, sid: str) -> bool:
        entry = next(
            (item for item in self.site["scps"] if item["id"] == sid), None
        )
        if not entry:
            self.show_error(
                "A dokumentum nem található",
                f"Az SCP-{sid} bejegyzés már nem szerepel az archívumban.",
            )
            return False
        self.current_id = sid
        self.is_new = False
        self.draft = deepcopy(entry)
        self._fill_fields(self.draft)
        self._set_dirty(False)
        self._show_editor(True)
        self._set_active_row()
        row = getattr(self, "_rows", {}).get(sid)
        if row:
            def scroll_to_row(_dt) -> None:
                if row.parent is self.list_box:
                    self.list_scroll.scroll_to(row, padding=dp(24))

            Clock.schedule_once(scroll_to_row, 0)
        return True

    def load_entry(self, sid: str) -> bool:
        if self.dirty:
            self._ask_unsaved(lambda: self._load_entry(sid))
            return False
        return self._load_entry(sid)

    def select_entry(self, sid: str) -> None:
        if self.is_new and not self.dirty:
            self._load_entry(sid)
            return
        if self.dirty:
            self._ask_unsaved(lambda: self._load_entry(sid))
            return
        self._load_entry(sid)

    def _show_editor(self, visible: bool) -> None:
        self.editor_host.clear_widgets()
        self.editor_host.add_widget(
            self.editor_view if visible else self.empty_view
        )

    def _fill_fields(self, entry: dict[str, Any]) -> None:
        self._syncing = True
        try:
            self.id_input.text = str(entry.get("id") or "")
            self.title_input.text = str(entry.get("title") or "")
            self.description_input.text = str(entry.get("description") or "")
            bullets = entry.get("bullets") or []
            self.bullets_input.text = "\n".join(
                str(item) for item in bullets
            ) if isinstance(bullets, list) else ""
        finally:
            self._syncing = False
        self._update_editor_header()
        self._refresh_preview()

    def _sync_draft_from_fields(self) -> None:
        if not self.draft:
            return
        self.draft["id"] = self.id_input.text.strip()
        self.draft["title"] = self.title_input.text.strip()
        self.draft["description"] = self.description_input.text.strip()
        self.draft["bullets"] = [
            line.strip()
            for line in self.bullets_input.text.splitlines()
            if line.strip()
        ]

    def _on_id_changed(self, input_widget, value: str) -> None:
        if self._syncing:
            return
        clean = "".join(char for char in value if char.isdigit())[:4]
        if clean != value:
            self._syncing = True
            try:
                input_widget.text = clean
            finally:
                self._syncing = False
        self._on_field_changed(input_widget, clean)

    def _on_field_changed(self, *_args) -> None:
        if self._syncing or not self.draft:
            return
        self._sync_draft_from_fields()
        self._set_dirty(True)
        self._update_editor_header()
        self._refresh_preview()

    def _set_dirty(self, dirty: bool) -> None:
        self.dirty = dirty
        if dirty:
            self.dirty_chip.bg_color = hexc(GOLD_DIM)
            self.dirty_chip.border_color = hexc(GOLD, 0.4)
            self.dirty_label.text = "NEM MENTETT"
            self.dirty_label.color = hexc(GOLD)
        else:
            self.dirty_chip.bg_color = hexc(GREEN_DIM)
            self.dirty_chip.border_color = hexc(GREEN, 0.3)
            self.dirty_label.text = "MENTVE"
            self.dirty_label.color = hexc(GREEN)

    def _update_editor_header(self) -> None:
        if not self.draft:
            return
        sid = str(self.draft.get("id") or "")
        stats = model.entry_stats(self.draft)
        self.editor_id.text = f"SCP-{sid or '???'}"
        if self.is_new:
            self.editor_series.text = "ÚJ DOKUMENTUM"
        elif sid:
            self.editor_series.text = model.series_label(sid).upper()
        else:
            self.editor_series.text = ""
        self.editor_series.color = hexc(RED_BRIGHT if self.is_new else GOLD)
        self.editor_title.text = str(self.draft.get("title") or "Cím nélkül")
        meta = (
            f"{stats['bullets']} FELSOROLÁS · {stats['references']} HIVATKOZÁS "
            f"· {stats['characters']} KARAKTER"
        )
        if not self.is_new:
            index = next(
                (
                    pos
                    for pos, item in enumerate(self.site["scps"])
                    if item["id"] == self.current_id
                ),
                None,
            )
            if index is not None:
                meta += f" · {index + 1} / {len(self.site['scps'])}"
        self.editor_meta.text = meta
        self._set_dirty(self.dirty)

    def _refresh_preview(self) -> None:
        if not self.draft:
            return
        sid = str(self.draft.get("id") or "XXX")
        self.preview_id.text = f"SCP-{sid}"
        self.preview_series.text = (
            "ÚJ DOKUMENTUM"
            if self.is_new
            else model.series_label(sid).upper()
        )
        self.preview_title.text = str(
            self.draft.get("title") or "Cím nélkül"
        )
        text = model.excerpt(self.draft, 180)
        self.preview_excerpt.text = text or (
            "Az előnézet a leírás és a felsorolások kitöltése után jelenik meg."
        )
        self.preview_excerpt.color = hexc(MUTED if text else FAINT)

    # ------------------------------------------------------------------ #
    # Műveletek
    # ------------------------------------------------------------------ #

    def _ask_unsaved(self, then: Callable[[], None]) -> None:
        if not self.dirty:
            then()
            return

        def save_and_continue() -> None:
            if self.save():
                then()

        def discard_and_continue() -> None:
            self.dirty = False
            self._set_dirty(False)
            then()

        self._open_dialog(
            ActionDialog(
                "Nem mentett változások",
                "A jelenlegi szerkesztés még nincs mentve. Mentés, elvetés "
                "vagy visszatérés a szerkesztéshez?",
                actions=[
                    ("MÉGSE", "ghost", None),
                    ("ELVETÉS", "danger", discard_and_continue),
                    ("MENTÉS", "primary", save_and_continue),
                ],
            )
        )

    def new_entry(self) -> None:
        if self.load_error:
            self.show_error(
                "Szerkesztés letiltva",
                "Az adatfájl hibás, ezért előbb javítani kell. "
                "A részleteket a betöltési hiba mutatja.",
            )
            return
        if self.dirty:
            self._ask_unsaved(self._start_new)
            return
        self._start_new()

    def _start_new(self) -> None:
        try:
            entry = model.make_template_entry(self.site["scps"])
        except model.SiteError as exc:
            self.show_error("Nem hozható létre új dokumentum", str(exc))
            return
        if self.search_input.text:
            self.search_input.text = ""
        self.is_new = True
        self.current_id = None
        self.draft = entry
        self._fill_fields(entry)
        self._set_dirty(True)
        self._update_editor_header()
        self._refresh_preview()
        self._show_editor(True)
        self._set_active_row()
        self.notify(
            f"Új sablon: SCP-{entry['id']} – töltsd ki, majd mentsd."
        )
        Clock.schedule_once(
            lambda _dt: setattr(self.title_input, "focus", True), 0.1
        )

    def save(self) -> bool:
        if not self.draft:
            return False
        if self.load_error:
            self.show_error(
                "Szerkesztés letiltva",
                "Az adatfájl hibás, ezért a mentés nem indul. "
                "Javítsd a JSON-t, majd indítsd újra az admint.",
            )
            return False

        self._sync_draft_from_fields()
        entries: list[dict[str, Any]] = self.site["scps"]
        index: int | None = None
        if not self.is_new:
            index = next(
                (
                    pos
                    for pos, item in enumerate(entries)
                    if item["id"] == self.current_id
                ),
                None,
            )
            if index is None:
                self.show_error(
                    "A mentés nem sikerült",
                    "A szerkesztett dokumentum már nem található az "
                    "archívumban. Töltsd újra az admint.",
                )
                return False

        errors = model.validate_entry(self.draft, entries, index=index)
        if errors:
            self.show_error(
                "Javítás szükséges",
                "\n".join(f"• {error}" for error in errors),
            )
            return False

        if self.is_new:
            entries.append(deepcopy(self.draft))
        else:
            entries[index] = deepcopy(self.draft)
        entries.sort(key=lambda item: int(item["id"]))

        try:
            self.site = model.save_site(self.site, self.data_file)
        except model.SiteError as exc:
            self.show_error("A mentés nem sikerült", str(exc))
            return False

        self.is_new = False
        self.current_id = self.draft["id"]
        saved = next(
            (item for item in self.site["scps"] if item["id"] == self.current_id),
            None,
        )
        if saved:
            self.draft = deepcopy(saved)
        self.last_saved = datetime.now()
        self._fill_fields(self.draft or {})
        self._set_dirty(False)
        self._refresh_list()
        self._set_active_row()
        self._refresh_status()

        ok, message = self._run_build()
        if ok:
            self.build_status.text = (
                f"GENERÁLÁS: {datetime.now().strftime('%H:%M:%S')} · OK"
            )
            self.build_status.color = hexc(GREEN)
            self.notify("Mentve, az oldalak újragenerálva.")
        else:
            self.build_status.text = "GENERÁLÁS: HIBA"
            self.build_status.color = hexc(RED_BRIGHT)
            self.show_error(
                "Az oldalak újragenerálása nem sikerült",
                message[-1800:],
            )
        return True

    def apply_template(self) -> None:
        if not self.draft:
            return

        def apply_now() -> None:
            self.draft = model.apply_template(self.draft or {})
            self._fill_fields(self.draft)
            self._set_dirty(True)
            self._update_editor_header()
            self._refresh_preview()
            self.notify("Az SCP-cikk sablon beillesztve.")

        has_content = bool(
            (self.draft.get("description") or "").strip()
            or (self.draft.get("bullets") or [])
        )
        if has_content:
            self._open_dialog(
                ConfirmDialog(
                    "Sablon beillesztése",
                    "A jelenlegi leírás és felsorolások helyére kerül az "
                    "SCP-cikk sablon. Folytatod?",
                    confirm_text="BESZÚRÁS",
                    cancel_text="MÉGSE",
                    danger=False,
                    on_confirm=apply_now,
                )
            )
        else:
            apply_now()

    def revert_current(self) -> None:
        if not self.draft:
            return
        if not self.dirty:
            return

        def revert_now() -> None:
            if self.is_new:
                self.dirty = False
                self.is_new = False
                self.current_id = None
                self.draft = None
                self._show_editor(False)
                self._refresh_list()
                self.notify("Az új dokumentum elvetve.")
            else:
                self._load_entry(self.current_id or "")

        self._open_dialog(
            ConfirmDialog(
                "Változások elvetése",
                "A nem mentett módosítások elvesznek. Biztos vagy benne?",
                confirm_text="ELVETÉS",
                cancel_text="MÉGSE",
                danger=True,
                on_confirm=revert_now,
            )
        )

    def delete_current(self) -> None:
        if self.load_error:
            self.show_error(
                "Szerkesztés letiltva",
                "Az adatfájl hibás, ezért a törlés nem indul.",
            )
            return
        if self.is_new:
            self._open_dialog(
                ConfirmDialog(
                    "Új dokumentum eldobása",
                    "Az új dokumentum még nincs mentve. Eldobod?",
                    confirm_text="ELDOBÁS",
                    cancel_text="MÉGSE",
                    danger=True,
                    on_confirm=self._discard_new,
                )
            )
            return
        if not self.current_id:
            return
        entry = next(
            (
                item
                for item in self.site["scps"]
                if item["id"] == self.current_id
            ),
            None,
        )
        if not entry:
            return
        self._open_dialog(
            ConfirmDialog(
                "Dokumentum törlése",
                f"Biztosan törlöd az SCP-{entry['id']} – "
                f"{entry['title']} dokumentumot? Az adatfájlról mentés "
                "előtt biztonsági másolat készül.",
                confirm_text="TÖRLÉS",
                cancel_text="MÉGSE",
                danger=True,
                on_confirm=lambda: self._delete_entry(entry["id"]),
            )
        )

    def _discard_new(self) -> None:
        self.dirty = False
        self.is_new = False
        self.current_id = None
        self.draft = None
        self._show_editor(False)
        self._refresh_list()
        self.notify("Az új dokumentum elvetve.")

    def _delete_entry(self, sid: str) -> None:
        entries = self.site["scps"]
        index = next(
            (pos for pos, item in enumerate(entries) if item["id"] == sid),
            None,
        )
        if index is None:
            return
        del entries[index]

        try:
            self.site = model.save_site(self.site, self.data_file)
        except model.SiteError as exc:
            self.show_error("A törlés nem sikerült", str(exc))
            return

        self.last_saved = datetime.now()
        self.dirty = False
        self.is_new = False
        self.current_id = None
        self.draft = None
        self._refresh_list()
        self._refresh_status()

        ok, message = self._run_build()
        if ok:
            self.build_status.text = (
                f"GENERÁLÁS: {datetime.now().strftime('%H:%M:%S')} · OK"
            )
            self.build_status.color = hexc(GREEN)
        else:
            self.build_status.text = "GENERÁLÁS: HIBA"
            self.build_status.color = hexc(RED_BRIGHT)
            self.show_error(
                "Az oldalak újragenerálása nem sikerült",
                message[-1800:],
            )

        if self.site["scps"]:
            next_index = min(index, len(self.site["scps"]) - 1)
            self._load_entry(self.site["scps"][next_index]["id"])
        else:
            self._show_editor(False)
        self.notify(f"SCP-{sid} törölve.")

    def rebuild(self) -> None:
        if self.dirty:
            self.notify(
                "Előbb mentsd a módosításokat – a mentés automatikusan "
                "újragenerál."
            )
            return
        ok, message = self._run_build()
        if ok:
            self.build_status.text = (
                f"GENERÁLÁS: {datetime.now().strftime('%H:%M:%S')} · OK"
            )
            self.build_status.color = hexc(GREEN)
            self.notify("Az oldalak újragenerálva.")
        else:
            self.build_status.text = "GENERÁLÁS: HIBA"
            self.build_status.color = hexc(RED_BRIGHT)
            self.show_error(
                "Az oldalak újragenerálása nem sikerült",
                message[-1800:],
            )

    def open_preview(self) -> None:
        if not self.draft:
            return
        if self.dirty or self.is_new:
            if not self.save():
                return
        sid = self.current_id
        if not sid:
            return
        path = model.ROOT / "scp" / f"scp-{sid}.html"
        if not path.exists():
            ok, message = self._run_build()
            if not ok:
                self.show_error("Az előnézet nem készíthető el", message)
                return
        if not path.exists():
            self.show_error(
                "Az előnézet nem készíthető el",
                f"A generált oldal nem található: {path}",
            )
            return
        try:
            opened = webbrowser.open(path.as_uri())
        except Exception:
            opened = False
        if opened:
            self.notify(f"Előnézet megnyitva: SCP-{sid}")
        else:
            self.notify(f"Előnézet: {path}")

    def _run_build(self) -> tuple[bool, str]:
        """Éles adatfájlnál futtatja a generátort; egyéni fájlnál nem."""
        try:
            same_file = self.data_file.resolve() == model.DATA_FILE.resolve()
        except OSError:
            same_file = False
        if not same_file:
            return True, "Egyéni adatfájl – a generálás kihagyva."
        return model.run_build(model.ROOT)

    def _refresh_status(self) -> None:
        try:
            shown_path = self.data_file.relative_to(model.ROOT)
        except ValueError:
            shown_path = self.data_file
        total = len(self.site["scps"])
        text = f"ADAT: {shown_path} · {total} DOKUMENTUM"
        if self.load_error:
            text = f"BETÖLTÉSI HIBA · {shown_path}"
            self.status_left.color = hexc(RED_BRIGHT)
        else:
            self.status_left.color = hexc(FAINT)
        self.status_left.text = text

    # ------------------------------------------------------------------ #
    # Dialógusok és értesítések
    # ------------------------------------------------------------------ #

    def _open_dialog(self, dialog: ModalView) -> None:
        self._dialog_count += 1

        def closed(*_args) -> None:
            self._dialog_count = max(0, self._dialog_count - 1)
            dialog.unbind(on_dismiss=closed)

        dialog.bind(on_dismiss=closed)
        dialog.open()

    def notify(self, message: str) -> None:
        toast = getattr(self, "toast", None)
        if toast:
            toast.show(message)

    def show_error(self, title: str, message: str) -> None:
        self._open_dialog(
            MessageDialog(title, message, danger=True)
        )

    def confirm(
        self,
        title: str,
        message: str,
        on_confirm: Callable[[], None],
        *,
        confirm_text: str = "IGEN",
    ) -> None:
        self._open_dialog(
            ConfirmDialog(
                title,
                message,
                confirm_text=confirm_text,
                cancel_text="MÉGSE",
                danger=True,
                on_confirm=on_confirm,
            )
        )

    # ------------------------------------------------------------------ #
    # Billentyűk és kilépés
    # ------------------------------------------------------------------ #

    def _on_key_down(self, _window, key, _scancode, _codepoint, modifiers):
        if self._dialog_count:
            return False
        modifiers = modifiers or []
        ctrl = any(
            modifier in modifiers
            for modifier in ("ctrl", "lctrl", "rctrl")
        )
        if ctrl and key == ord("s"):
            self.save()
            return True
        if ctrl and key == ord("n"):
            self.new_entry()
            return True
        if ctrl and key == ord("f"):
            self.search_input.focus = True
            return True
        if key == 286:  # F5
            self.rebuild()
            return True
        return False

    def _on_request_close(self, *_args):
        if not self.dirty:
            return False
        if self._closing:
            return True
        self._closing = True

        def cancel() -> None:
            self._closing = False

        def discard_and_close() -> None:
            self._closing = False
            self.dirty = False
            self.stop()

        def save_and_close() -> None:
            if self.save():
                self._closing = False
                self.stop()
            else:
                self._closing = False

        self._open_dialog(
            ActionDialog(
                "Kilépés mentetlen változásokkal",
                "A szerkesztőben nem mentett módosítások vannak. "
                "Mentés, elvetés vagy visszatérés?",
                actions=[
                    ("MÉGSE", "ghost", cancel),
                    ("ELVETÉS ÉS KILÉPÉS", "danger", discard_and_close),
                    ("MENTÉS ÉS KILÉPÉS", "primary", save_and_close),
                ],
            )
        )
        return True


if __name__ == "__main__":
    AdminApp().run()
