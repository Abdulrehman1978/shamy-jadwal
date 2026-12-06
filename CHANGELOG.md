# Changelog

## 0.1.0

- `width`, `char_width`, `pad` and `truncate` measure and fill on the cells a terminal draws,
  so the vowel marks and the direction controls stop breaking alignment.
- `table` and `column_widths` render a table with per-column alignment, a plain or boxed style
  and an optional cap that truncates wide cells.
- `write_csv` writes UTF-8 with a byte order mark and `\r\n` line endings, which is what makes
  Excel read Arabic; `read_csv` reads a BOM, plain UTF-8 or the legacy cp1256 code page.
- `detect_encoding`, `has_bom` and `to_csv_text` for the parts of that job you need on their own.
- A command line for all of it.
