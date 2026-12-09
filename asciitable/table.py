"""Render aligned text tables in ASCII, Markdown or Unicode box style."""

import csv
import io
import json

__all__ = ["render_table", "table_from_csv", "table_from_dicts"]

_NUMERIC_RE = __import__("re").compile(r"^-?\d+(\.\d+)?$")

_STYLES = {
    "ascii": {"h": "-", "v": "|", "top": None, "mid": "+", "bottom": None, "ellipsis": "..."},
    "markdown": {"h": "|", "v": "|", "top": None, "mid": None, "bottom": None, "ellipsis": "..."},
    "unicode": {"h": "─", "v": "│", "top": ("┌", "┬", "┐"), "mid": ("├", "┼", "┤"),
                "bottom": ("└", "┴", "┘"), "ellipsis": "…"},
}


def _cell_text(value):
    if value is None:
        return ""
    return str(value).replace("\n", " ").replace("\r", " ")


def _normalize(rows, headers):
    rows = list(rows)
    if rows and isinstance(rows[0], dict):
        dict_rows = rows
        hdrs = list(headers) if headers else list(dict_rows[0].keys())
        body = [[_cell_text(r.get(h)) for h in hdrs] for r in dict_rows]
        return [str(h) for h in hdrs], body
    if headers:
        hdrs = [str(h) for h in headers]
    elif rows:
        hdrs = [str(i + 1) for i in range(len(rows[0]))]
    else:
        raise ValueError("cannot render a table with no headers and no rows")
    body = []
    for r in rows:
        cells = [_cell_text(c) for c in r]
        if len(cells) < len(hdrs):
            cells += [""] * (len(hdrs) - len(cells))
        body.append(cells[:len(hdrs)])
    return hdrs, body


def _alignments(headers, body, align):
    aligns = []
    for idx, header in enumerate(headers):
        a = None
        if isinstance(align, dict):
            a = align.get(header)
        elif isinstance(align, (list, tuple)) and idx < len(align):
            a = align[idx]
        elif isinstance(align, str):
            a = align
        if a:
            a = a.lower()
            if a in ("l", "left"):
                aligns.append("l")
            elif a in ("c", "center", "centre"):
                aligns.append("c")
            elif a in ("r", "right"):
                aligns.append("r")
            else:
                raise ValueError(f"invalid alignment {a!r} (expected l, c or r)")
            continue
        numeric = body and all(
            _NUMERIC_RE.match(row[idx]) for row in body if row[idx] != "")
        aligns.append("r" if numeric else "l")
    return aligns


def _pad(text, width, align):
    if align == "r":
        return text.rjust(width)
    if align == "c":
        return text.center(width)
    return text.ljust(width)


def _sort_body(headers, body, sort_by, reverse):
    if sort_by not in headers:
        raise ValueError(f"unknown sort column {sort_by!r}; headers: {headers}")
    idx = headers.index(sort_by)

    def key(cell):
        try:
            return (0, float(cell), "")
        except (TypeError, ValueError):
            return (1, 0.0, cell)

    present = [r for r in body if r[idx] != ""]
    blanks = [r for r in body if r[idx] == ""]
    present.sort(key=lambda r: key(r[idx]), reverse=reverse)
    return present + blanks  # blanks last in both directions


def render_table(rows, headers=None, style="ascii", align=None, max_width=None,
                 sort_by=None, reverse=False):
    """Render `rows` (list of dicts or lists) as a table string."""
    if style not in _STYLES:
        raise ValueError(f"unknown style {style!r} (expected ascii, markdown, unicode)")
    spec = _STYLES[style]
    hdrs, body = _normalize(rows, headers)
    if sort_by is not None:
        body = _sort_body(hdrs, body, sort_by, reverse)
    aligns = _alignments(hdrs, body, align)

    if max_width is not None:
        if max_width < 4:
            raise ValueError("max_width must be at least 4")
        ellipsis = spec["ellipsis"]

        def trunc(text):
            if len(text) <= max_width:
                return text
            return text[:max_width - len(ellipsis)] + ellipsis

        hdrs = [trunc(h) for h in hdrs]
        body = [[trunc(c) for c in row] for row in body]

    widths = []
    for idx, header in enumerate(hdrs):
        width = len(header)
        for row in body:
            width = max(width, len(row[idx]))
        widths.append(width)

    def fmt_row(cells):
        inner = (" " + spec["v"] + " ").join(
            _pad(cells[i], widths[i], aligns[i]) for i in range(len(widths)))
        return f"{spec['v']} {inner} {spec['v']}"

    if style == "markdown":
        seps = []
        for a in aligns:
            seps.append(":---:" if a == "c" else "---:" if a == "r" else ":---")
        lines = [fmt_row(hdrs), "|" + "|".join(seps) + "|"]
        lines += [fmt_row(r) for r in body]
        return "\n".join(lines)

    def border(left, joiner, right):
        return left + joiner.join(spec["h"] * (w + 2) for w in widths) + right

    lines = []
    if style == "unicode":
        top, mid, bottom = spec["top"], spec["mid"], spec["bottom"]
        lines.append(border(top[0], top[1], top[2]))
        lines.append(fmt_row(hdrs))
        lines.append(border(mid[0], mid[1], mid[2]))
        lines += [fmt_row(r) for r in body]
        lines.append(border(bottom[0], bottom[1], bottom[2]))
        return "\n".join(lines)

    lines.append(border("+", "+", "+"))
    lines.append(fmt_row(hdrs))
    lines.append(border("+", "+", "+"))
    lines += [fmt_row(r) for r in body]
    lines.append(border("+", "+", "+"))
    return "\n".join(lines)


def table_from_csv(text, **kwargs):
    reader = csv.reader(io.StringIO(text))
    rows = [r for r in reader if r]
    if not rows:
        return render_table([], headers=["(empty)"], **kwargs)
    return render_table(rows[1:], headers=rows[0], **kwargs)


def table_from_dicts(rows, **kwargs):
    return render_table(rows, **kwargs)


def rows_from_json(text):
    data = json.loads(text)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError("JSON input must be a list (of objects or arrays)")
    return data
