"""Synthetic tests for ColorTable rendering regression.

Tests that ColorTable.get_string() output matches the expected format
for themed tables — specifically that the output begins with the border/junction
characters, not with an extra color prefix.
"""
from __future__ import annotations

from prettytable.colortable import RESET_CODE, ColorTable, Theme, Themes


def _make_ocean_table(title=None, header=True):
    """Create a small ColorTable with the OCEAN theme."""
    table = ColorTable(
        ("A", "B", "C"),
        theme=Themes.OCEAN,
    )
    if title:
        table.title = title
    table.header = header
    table.add_row([1, 2, 3])
    return table


def test_themed_table_no_extra_prefix():
    """The string output of a themed ColorTable should NOT start with the
    default_color escape when a themed junction/border character already
    contains that color information.  The output should begin directly with
    the first border character (the junction char with its own color code).
    """
    table = _make_ocean_table()
    result = str(table)

    # OCEAN theme: junction_color is "\x1b[36m", junction_char is "+"
    # The output must start with the junction color, not with the default color
    ocean_junction_color = "\x1b[36m"
    ocean_default_color = "\x1b[96m"

    assert result.startswith(ocean_junction_color), (
        f"Expected output to start with junction color {ocean_junction_color!r}, "
        f"but it starts with {result[:20]!r}"
    )
    # Specifically, it should NOT start with the default color
    assert not result.startswith(ocean_default_color + ocean_junction_color), (
        "Output should not have an extra default_color prefix before the "
        "first junction character"
    )


def test_themed_table_with_title_no_extra_prefix():
    """Same check with a title — the output should start with the
    junction character, not a spurious default_color prefix."""
    table = _make_ocean_table(title="Test Title")
    result = str(table)

    ocean_junction_color = "\x1b[36m"
    ocean_default_color = "\x1b[96m"

    assert result.startswith(ocean_junction_color), (
        f"Expected output to start with junction color {ocean_junction_color!r}, "
        f"but it starts with {result[:20]!r}"
    )
    assert not result.startswith(ocean_default_color + ocean_junction_color)


def test_themed_table_ends_with_single_reset():
    """The table output should end with exactly one RESET_CODE, not
    default_color + RESET_CODE or double RESET_CODE."""
    table = _make_ocean_table()
    result = str(table)

    # Must end with RESET_CODE
    assert result.endswith(RESET_CODE)
    # Must not end with double reset or default_color + reset
    ocean_default_color = "\x1b[96m"
    assert not result.endswith(ocean_default_color + RESET_CODE + RESET_CODE), (
        "Output should not end with default_color + double RESET_CODE"
    )


def test_themed_rendering_exact_match():
    """Build the expected output for a simple themed table character by
    character and verify it matches exactly."""
    # OCEAN theme colors
    junction = "\x1b[36m+\x1b[0m\x1b[96m"
    horiz = "\x1b[34m-\x1b[0m\x1b[96m"
    vert = "\x1b[34m|\x1b[0m\x1b[96m"

    # +---+---+---+
    # | A | B | C |
    # +---+---+---+
    # | 1 | 2 | 3 |
    # +---+---+---+
    hrule = (junction + horiz * 3) * 3 + junction
    header_row = (
        vert + " A " + vert + " B " + vert + " C " + vert
    )
    data_row = (
        vert + " 1 " + vert + " 2 " + vert + " 3 " + vert
    )

    expected = "\n".join([hrule, header_row, hrule, data_row, hrule]) + RESET_CODE

    table = _make_ocean_table()
    result = str(table)

    assert result == expected, (
        f"Themed table output mismatch.\n"
        f"Expected starts with: {expected[:60]!r}\n"
        f"Got starts with:      {result[:60]!r}"
    )


def test_default_theme_unchanged():
    """A ColorTable with the DEFAULT theme (no colors) should produce
    identical output to a plain PrettyTable, except for a trailing reset."""
    from prettytable import PrettyTable

    ct = ColorTable(("X", "Y"))
    ct.add_row([1, 2])

    pt = PrettyTable(("X", "Y"))
    pt.add_row([1, 2])

    color_str = str(ct).replace(RESET_CODE, "")
    plain_str = str(pt)

    assert color_str == plain_str, (
        f"Default-themed ColorTable should match PrettyTable output.\n"
        f"ColorTable (stripped): {color_str!r}\n"
        f"PrettyTable:          {plain_str!r}"
    )


def test_custom_theme_no_prefix():
    """A custom theme with explicit colors should also not have a
    spurious prefix in the output."""
    theme = Theme(
        default_color="33",
        vertical_color="31",
        horizontal_color="32",
        junction_color="34",
    )
    table = ColorTable(("Col1", "Col2"), theme=theme)
    table.add_row(["a", "b"])
    result = str(table)

    # Should start with junction color, not default color
    junction_color = "\x1b[34m"
    default_color = "\x1b[33m"

    assert result.startswith(junction_color), (
        f"Expected output to start with junction color, got: {result[:30]!r}"
    )
    assert not result.startswith(default_color + junction_color), (
        "Output should not have a redundant default_color prefix"
    )
