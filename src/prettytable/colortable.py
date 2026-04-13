from __future__ import annotations

import re

from .prettytable import PrettyTable

try:
    from colorama import init

    init()
except ImportError:
    pass


RESET_CODE = "\x1b[0m"

# Mapping of common color names to ANSI codes
_NAMED_COLORS: dict[str, str] = {
    "black": "30",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "magenta": "35",
    "cyan": "36",
    "white": "37",
    "bright_black": "90",
    "bright_red": "91",
    "bright_green": "92",
    "bright_yellow": "93",
    "bright_blue": "94",
    "bright_magenta": "95",
    "bright_cyan": "96",
    "bright_white": "97",
}

_HEX_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{6})$")


class Theme:
    def __init__(
        self,
        default_color: str = "",
        vertical_char: str = "|",
        vertical_color: str = "",
        horizontal_char: str = "-",
        horizontal_color: str = "",
        junction_char: str = "+",
        junction_color: str = "",
        header_color: str = "",
    ) -> None:
        self.default_color = Theme.format_code(default_color)
        self.vertical_char = vertical_char
        self.vertical_color = Theme.format_code(vertical_color)
        self.horizontal_char = horizontal_char
        self.horizontal_color = Theme.format_code(horizontal_color)
        self.junction_char = junction_char
        self.junction_color = Theme.format_code(junction_color)
        self.header_color = Theme.format_code(header_color)

    @staticmethod
    def format_code(s: str) -> str:
        """Takes string and intelligently puts it into an ANSI escape sequence.

        Supports:
        - Empty/whitespace strings → empty string (no color)
        - Raw ANSI escape sequences (e.g. ``\\x1b[31m``) → passed through
        - Plain ANSI numeric codes (e.g. ``"31"``, ``"38;5;223"``) → wrapped
        - Named colors (e.g. ``"red"``, ``"bright_cyan"``) → mapped to ANSI
        - RGB hex colors (e.g. ``"#FF5733"``) → converted to 24-bit ANSI
        """
        if s.strip() == "":
            return ""
        elif s.startswith("\x1b["):
            return s
        # Support named colors
        lower = s.strip().lower()
        if lower in _NAMED_COLORS:
            return f"\x1b[{_NAMED_COLORS[lower]}m"
        # Support RGB hex colors like "#FF5733"
        hex_match = _HEX_COLOR_RE.match(s.strip())
        if hex_match:
            hex_str = hex_match.group(1)
            r = int(hex_str[0:2], 16)
            g = int(hex_str[2:4], 16)
            b = int(hex_str[4:6], 16)
            return f"\x1b[38;2;{r};{g};{b}m"
        return f"\x1b[{s}m"


class Themes:
    DEFAULT = Theme()
    DYSLEXIA_FRIENDLY = Theme(
        default_color="38;5;223",
        vertical_color="38;5;22",
        horizontal_color="38;5;22",
        junction_color="38;5;58",
    )
    EARTH = Theme(
        default_color="33",
        vertical_color="38;5;94",
        horizontal_color="38;5;22",
        junction_color="38;5;130",
    )
    GLARE_REDUCTION = Theme(
        default_color="38;5;252",
        vertical_color="38;5;240",
        horizontal_color="38;5;240",
        junction_color="38;5;246",
    )
    HIGH_CONTRAST = Theme(
        default_color="97",
        vertical_color="91",
        horizontal_color="94",
        junction_color="93",
    )
    LAVENDER = Theme(
        default_color="38;5;183",
        vertical_color="35",
        horizontal_color="38;5;147",
        junction_color="38;5;219",
    )
    OCEAN = Theme(
        default_color="96",
        vertical_color="34",
        horizontal_color="34",
        junction_color="36",
    )
    OCEAN_DEEP = Theme(
        default_color="96",
        vertical_color="34",
        horizontal_color="36",
        junction_color="94",
    )
    PASTEL = Theme(
        default_color="38;5;223",
        vertical_color="38;5;152",
        horizontal_color="38;5;187",
        junction_color="38;5;157",
    )


class ColorTable(PrettyTable):
    def __init__(self, field_names=None, **kwargs) -> None:
        super().__init__(field_names=field_names, **kwargs)
        # TODO: Validate option

        self.theme = kwargs.get("theme") or Themes.DEFAULT

    @property
    def theme(self) -> Theme:
        return self._theme

    @theme.setter
    def theme(self, value: Theme) -> None:
        self._theme = value
        self.update_theme()

    def update_theme(self) -> None:
        theme = self._theme

        self._vertical_char = (
            theme.vertical_color
            + theme.vertical_char
            + RESET_CODE
            + theme.default_color
        )

        self._horizontal_char = (
            theme.horizontal_color
            + theme.horizontal_char
            + RESET_CODE
            + theme.default_color
        )

        self._junction_char = (
            theme.junction_color
            + theme.junction_char
            + RESET_CODE
            + theme.default_color
        )

    def get_string(self, **kwargs) -> str:
        result = super().get_string(**kwargs)
        # Apply default color prefix so the entire table output is properly
        # wrapped in the theme's default color from the very first character
        prefix = self._theme.default_color
        return prefix + result + RESET_CODE
