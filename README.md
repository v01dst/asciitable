# asciitable

Aligned terminal tables from rows of dicts or lists — **ASCII**, **Markdown**
and **Unicode box** styles. Pure Python, zero dependencies.

```python
from asciitable import render_table

print(render_table(
    [{"name": "Ali", "age": 30}, {"name": "Mona", "age": 25}],
    style="unicode"))          # or "ascii" / "markdown"
```

```
┌──────┬─────┐
│ name │ age │
├──────┼─────┤
│ Ali  │  30 │
│ Mona │  25 │
└──────┴─────┘
```

Behavior:

- Headers come from dict keys (or the `headers=` argument for list rows).
- Fully-numeric columns are right-aligned automatically; override per column
  with `align=["l", "c", "r"]` or `align={"age": "c"}`.
- `max_width=N` caps column widths with an ellipsis (`…` / `...`).
- `None` renders empty; newlines inside cells become spaces.

## CLI

```bash
asciitable data.csv                       # CSV from a file (first row = headers)
asciitable data.json --style markdown     # JSON list of objects/arrays
cat data.csv | asciitable - --style unicode
asciitable data.csv --max-width 20
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see `LICENSE`.
