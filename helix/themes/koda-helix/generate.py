#!/usr/bin/env python3
"""Generate Helix themes from the koda.nvim palettes.

Palettes are copied from lua/koda/palette/*.lua in
https://github.com/oskarnurm/koda.nvim and the scope mapping follows the
highlight groups in lua/koda/groups/*.lua (base, syntax, treesitter, lsp,
gitsigns, mini, modes, flash, rainbow-delimiters).
"""
import sys
from pathlib import Path

KEYS = [
    "bg", "fg", "dim", "line", "keyword", "type", "operator", "comment",
    "border", "emphasis", "func", "string", "char", "special", "const",
    "highlight", "info", "success", "warning", "danger", "green", "orange",
    "red", "pink", "cyan",
]

PALETTES = {
    "dark": dict(
        bg="#101010", fg="#b0b0b0", dim="#474747", line="#272727",
        keyword="#777777", type="#777777", operator="#777777", comment="#50585d",
        border="#ffffff", emphasis="#ffffff", func="#ffffff", string="#ffffff",
        char="#ffffff", special="#ffffff", const="#d9ba73", highlight="#458ee6",
        info="#8ebeec", success="#86cd82", warning="#d9ba73", danger="#ff7676",
        green="#14ba19", orange="#ff5733", red="#701516", pink="#f2a4db",
        cyan="#5abfb5",
    ),
    "light": dict(
        bg="#faf9f5", fg="#101010", dim="#cccccc", line="#ebebeb",
        keyword="#666666", type="#666666", operator="#3d3d3d", comment="#969ba5",
        border="#000000", emphasis="#000000", func="#000000", string="#407f00",
        char="#407f00", special="#b07700", const="#b07700", highlight="#0253be",
        info="#0253be", success="#407f00", warning="#b07700", danger="#ca0043",
        green="#019833", orange="#f54d27", red="#701516", pink="#a200d1",
        cyan="#007d7d",
    ),
    "moss": dict(
        bg="#0e1415", fg="#cecece", dim="#30464a", line="#182325",
        keyword="#999999", type="#708b8d", operator="#708b8d", comment="#707070",
        border="#cecece", emphasis="#71ade7", func="#71ade7", string="#95cb82",
        char="#dfdf8e", special="#dfdf8e", const="#dfdf8e", highlight="#cd974b",
        info="#8ebeec", success="#6abf40", warning="#ec8013", danger="#d2322d",
        green="#95cb82", orange="#ec8013", red="#c33c33", pink="#cc8bc9",
        cyan="#47bea9",
    ),
    "glade": dict(
        bg="#f7f7f7", fg="#000000", dim="#bfd9d9", line="#e2eeee",
        keyword="#525252", type="#708b8d", operator="#708b8d", comment="#696969",
        border="#999999", emphasis="#325cc0", func="#325cc0", string="#448c27",
        char="#7a3e9d", special="#7a3e9d", const="#7a3e9d", highlight="#bc7500",
        info="#007acc", success="#448c27", warning="#bc7500", danger="#d13e23",
        green="#448c27", orange="#ec8013", red="#aa3731", pink="#7a3e9d",
        cyan="#0083b2",
    ),
}

# Custom variant: koda-moss with a near-black background and a green cursor.
PALETTES["deep"] = {**PALETTES["moss"], "bg": "#050505"}
CURSOR_OVERRIDES = {"deep": "#40ff40"}

DESCRIPTIONS = {
    "dark": "Koda Dark",
    "light": "Koda Light",
    "moss": "Koda Moss",
    "glade": "Koda Glade",
    "deep": "Koda Deep (koda-moss with a #050505 background and a #40ff40 cursor)",
}


def blend(fg: str, bg: str, alpha: float) -> str:
    """Same as koda.utils.blend."""
    f = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    out = [int(min(max(0, alpha * x + (1 - alpha) * y), 255) + 0.5) for x, y in zip(f, b)]
    return "#{:02x}{:02x}{:02x}".format(*out)


# (scope, style) pairs. A style is a palette name (fg only) or a dict.
def B(fg, *mods, bg=None):
    d = {"fg": fg}
    if bg:
        d["bg"] = bg
    if mods:
        d["modifiers"] = list(mods)
    return d


SYNTAX = [
    # Syntax groups / treesitter captures, mapped to Helix scopes
    ("attribute", "keyword"),
    ("type", "type"),
    ("type.builtin", "type"),
    ("type.parameter", "type"),
    ("type.enum.variant", "const"),
    ("constructor", "fg"),
    ("constant", "const"),
    ("constant.builtin", "const"),
    ("constant.builtin.boolean", "const"),
    ("constant.character", "char"),
    ("constant.character.escape", "fg"),      # @string.escape -> Special
    ("constant.numeric", "const"),
    ("string", "string"),
    ("string.regexp", "string"),
    ("string.special", "fg"),                 # Special
    ("string.special.path", "fg"),
    ("string.special.symbol", "fg"),
    ("string.special.url", {"fg": "fg", "underline": {"style": "line"}}),
    ("comment", "comment"),
    ("comment.line.documentation", "comment"),
    ("comment.block.documentation", "comment"),
    ("variable", "fg"),
    ("variable.builtin", "const"),            # self, this
    ("variable.parameter", "fg"),
    ("variable.other.member", "fg"),
    ("label", "keyword"),                     # @label -> Structure
    ("punctuation", "keyword"),
    ("punctuation.delimiter", "type"),        # Delimiter
    ("punctuation.bracket", "fg"),
    ("punctuation.special", "fg"),
    ("keyword", "keyword"),
    ("keyword.control.return", "emphasis"),
    ("keyword.operator", "operator"),
    ("operator", "operator"),
    ("function", B("func", "bold")),          # styles.functions = { bold = true }
    ("function.builtin", B("func", "bold")),
    ("function.method", B("func", "bold")),
    ("function.macro", "const"),              # Macro
    ("function.special", "const"),
    ("tag", "keyword"),
    ("tag.builtin", "fg"),
    ("namespace", "fg"),
    ("special", B("const", "bold")),          # picker match highlight (PmenuMatch)
    ("embedded", "fg"),
    # Markup
    ("markup.heading", B("emphasis", "bold")),
    ("markup.list", "emphasis"),
    ("markup.list.checked", "success"),
    ("markup.list.unchecked", "danger"),
    ("markup.bold", {"modifiers": ["bold"]}),
    ("markup.italic", {"modifiers": ["italic"]}),
    ("markup.strikethrough", B("danger", "crossed_out")),
    ("markup.link", {"fg": "emphasis", "underline": {"style": "line"}}),
    ("markup.link.label", "emphasis"),
    ("markup.link.text", "emphasis"),
    ("markup.link.url", {"fg": "info", "underline": {"style": "line"}}),
    ("markup.quote", "comment"),
    ("markup.raw", "const"),
    # Diff / VCS (gitsigns)
    ("diff.plus", "success"),
    ("diff.minus", "danger"),
    ("diff.delta", "warning"),
    ("diff.delta.moved", "info"),
    ("diff.delta.conflict", "danger"),
]

UI = [
    ("ui.background", {"bg": "bg"}),
    ("ui.background.separator", "dim"),
    ("ui.text", "fg"),
    ("ui.text.focus", B("fg", "bold", bg="line")),        # PmenuSel
    ("ui.text.inactive", "comment"),
    ("ui.text.info", "fg"),
    ("ui.text.directory", "emphasis"),                     # Directory
    ("ui.cursor", {"fg": "bg", "bg": "cursor_secondary"}),
    ("ui.cursor.primary", {"fg": "bg", "bg": "cursor"}),
    ("ui.cursor.match", B("special", "bold")),             # MatchParen
    ("ui.cursorline.primary", {"bg": "line"}),
    ("ui.cursorcolumn.primary", {"bg": "line"}),
    ("ui.selection", {"bg": "line"}),                      # Visual
    ("ui.selection.primary", {"bg": "dim"}),
    ("ui.highlight", {"bg": "line"}),
    ("ui.highlight.frameline", {"bg": "frameline"}),
    ("ui.gutter", {"bg": "bg"}),
    ("ui.linenr", "comment"),                              # LineNr
    ("ui.linenr.selected", B("special", "bold")),          # CursorLineNr
    ("ui.statusline", {"fg": "fg", "bg": "line"}),
    ("ui.statusline.inactive", {"fg": "comment", "bg": "line"}),
    ("ui.statusline.normal", {"fg": "bg", "bg": "fg"}),    # MiniStatuslineModeNormal
    ("ui.statusline.insert", {"fg": "bg", "bg": "const"}), # ModesInsert
    ("ui.statusline.select", {"fg": "bg", "bg": "highlight"}),  # ModesVisual
    ("ui.bufferline", {"fg": "comment", "bg": "bg"}),
    ("ui.bufferline.active", {"fg": "emphasis", "bg": "line"}),  # TabLineSel
    ("ui.bufferline.background", {"bg": "bg"}),
    ("ui.popup", {"bg": "bg"}),
    ("ui.popup.info", {"bg": "bg"}),
    ("ui.help", {"fg": "fg", "bg": "bg"}),
    ("ui.window", "border"),                               # WinSeparator
    ("ui.menu", {"fg": "fg", "bg": "bg"}),                 # Pmenu
    ("ui.menu.selected", B("fg", "bold", bg="line")),      # PmenuSel
    ("ui.menu.scroll", {"fg": "fg", "bg": "line"}),        # PmenuThumb
    ("ui.virtual.whitespace", "dim"),                      # NonText
    ("ui.virtual.indent-guide", "line"),
    ("ui.virtual.ruler", {"bg": "line"}),                  # ColorColumn
    ("ui.virtual.wrap", "dim"),
    ("ui.virtual.inlay-hint", "comment"),                  # LspInlayHint
    ("ui.virtual.jump-label", B("const", "bold")),         # FlashLabel
    ("ui.debug.breakpoint", "danger"),
    ("ui.debug.active", "warning"),
    ("tabstop", {"bg": "line"}),
    # Diagnostics
    ("error", "danger"),
    ("warning", "warning"),
    ("info", "fg"),
    ("hint", "info"),
    ("diagnostic.error", {"underline": {"color": "danger", "style": "line"}}),
    ("diagnostic.warning", {"underline": {"color": "warning", "style": "line"}}),
    ("diagnostic.info", {"underline": {"color": "fg", "style": "line"}}),
    ("diagnostic.hint", {"underline": {"color": "info", "style": "line"}}),
    ("diagnostic.unnecessary", {"modifiers": ["dim"]}),
    ("diagnostic.deprecated", {"modifiers": ["crossed_out"]}),
]

# rainbow-delimiters order: red, yellow, blue, orange, green, violet, cyan
RAINBOW = ["const", "info", "success", "cyan", "pink", "danger", "emphasis"]


def toml_value(v) -> str:
    if isinstance(v, str):
        return f'"{v}"'
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {toml_value(x)}" for k, x in v.items()) + " }"
    raise TypeError(v)


def render(variant: str) -> str:
    p = dict(PALETTES[variant])
    cursor = CURSOR_OVERRIDES.get(variant, p["fg"])  # nvim: Cursor = fg on fg
    extra = {
        "cursor": cursor,
        "cursor_secondary": blend(cursor, p["bg"], 0.5),
        "frameline": blend(p["warning"], p["bg"], 0.2),
    }
    width = max(len(f'"{s}"') for s, _ in SYNTAX + UI)
    out = [
        f"# {DESCRIPTIONS[variant]}",
        "# Helix port of koda.nvim by Oskar Nurm (MIT): https://github.com/oskarnurm/koda.nvim",
        "",
        "# Syntax",
    ]
    for scope, style in SYNTAX:
        out.append(f'{f"{chr(34)}{scope}{chr(34)}":<{width}} = {toml_value(style)}')
    out += ["", "# Interface"]
    for scope, style in UI:
        out.append(f'{f"{chr(34)}{scope}{chr(34)}":<{width}} = {toml_value(style)}')
    out += ["", f"rainbow = {toml_value(RAINBOW)}", "", "[palette]"]
    for k in KEYS:
        out.append(f'{k:<16} = "{p[k].lower()}"')
    out.append("")
    out.append("# Derived")
    for k, v in extra.items():
        out.append(f'{k:<16} = "{v}"')
    return "\n".join(out) + "\n"


def main():
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "themes")
    dest.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        path = dest / f"koda-{variant}.toml"
        path.write_text(render(variant))
        print("wrote", path)


if __name__ == "__main__":
    main()
