# Koda for Helix

Helix ports of the [koda.nvim](https://github.com/oskarnurm/koda.nvim) themes by Oskar Nurm (MIT), plus one extra variant.

| Theme        | Based on                                              |
| ------------ | ----------------------------------------------------- |
| `koda-dark`  | koda-dark                                             |
| `koda-light` | koda-light                                            |
| `koda-moss`  | koda-moss                                             |
| `koda-glade` | koda-glade                                            |
| `koda-deep`  | koda-moss with a `#050505` background and a `#40ff40` cursor |

## Install

```sh
mkdir -p ~/.config/helix/themes
cp koda-*.toml ~/.config/helix/themes/
```

Then in `~/.config/helix/config.toml`:

```toml
theme = "koda-deep"

# Or follow the terminal's light/dark mode:
# [theme]
# dark = "koda-moss"
# light = "koda-glade"

[editor]
color-modes = true   # colours the mode block in the statusline (normal / insert / select)
```

Or try one live with `:theme koda-deep`.

## Notes

- Each file has a `[palette]` table using koda's semantic names (`bg`, `fg`, `keyword`, `func`, `const`…), so you can recolour a theme by editing one line.
- The cursor uses the `cursor` palette entry. Secondary (multi-)cursors use a 50% blend of the cursor colour into the background.
- Primary selections use koda's `dim` colour and other selections use `line`, so selections stay visible when `cursorline` is on.
- `generate.py` rebuilds every theme from the palettes: `python3 generate.py <output-dir>`.
