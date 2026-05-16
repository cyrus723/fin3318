import base64
import contextlib
import html
import io
import json
import os
import re
import traceback
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "01_short_sale.ipynb"
HTML_PATH = ROOT / "wordpress" / "01_short_sale.html"

STYLE = """
<style>
  body { font-family: Arial, Helvetica, sans-serif; line-height: 1.5; color: #1f2933; max-width: 980px; margin: 0 auto; padding: 28px 22px 48px; background: #fff; }
  h1, h2, h3 { color: #1a3a5c; line-height: 1.2; }
  h1 { border-bottom: 3px solid #1a3a5c; padding-bottom: 0.25em; }
  h2 { margin-top: 1.6em; border-bottom: 1px solid #d7e2ee; padding-bottom: 0.2em; }
  h3 { margin-top: 1.25em; color: #2e6da4; }
  table { border-collapse: collapse; width: 100%; margin: 0.8em 0 1.1em; }
  th { background: #1a3a5c; color: #fff; text-align: left; }
  th, td { border: 1px solid #d7e2ee; padding: 7px 10px; }
  tr:nth-child(even) td { background: #f7fbff; }
  pre { background: #f5f7fa; border: 1px solid #d9e2ec; border-radius: 5px; padding: 12px 14px; overflow-x: auto; white-space: pre-wrap; }
  .cell { margin: 1.1em 0 1.4em; }
  .code-cell { border-left: 4px solid #d9e2ec; padding-left: 14px; }
  .input-label, .output-label { color: #52606d; font-size: 0.86em; font-weight: 700; margin: 0.5em 0 0.25em; }
  .output pre { background: #fbfcfe; }
  .error pre { background: #fff5f5; border-color: #f5c2c2; color: #9b1c1c; }
  img.figure { display: block; max-width: 100%; height: auto; margin: 0.9em auto; border: 1px solid #d9e2ec; border-radius: 5px; }
  hr { border: 0; border-top: 1px solid #d7e2ee; margin: 1.4em 0; }
  code { background: #f1f5f9; padding: 1px 4px; border-radius: 3px; }
</style>
"""


def source_text(cell):
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else source


def inline_markup(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def render_table(lines):
    rows = []
    for line in lines:
        cells = [inline_markup(c.strip()) for c in line.strip().strip("|").split("|")]
        rows.append(cells)

    if len(rows) < 2:
        return "<pre>" + html.escape("\n".join(lines)) + "</pre>"

    out = ["<table><thead><tr>"]
    out.extend(f"<th>{cell}</th>" for cell in rows[0])
    out.append("</tr></thead><tbody>")
    for row in rows[2:]:
        out.append("<tr>")
        out.extend(f"<td>{cell}</td>" for cell in row)
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def render_markdown(markdown):
    lines = markdown.splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if in_ol:
                out.append("</ol>")
                in_ol = False
            i += 1
            continue

        if stripped == "---":
            out.append("<hr/>")
            i += 1
            continue

        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and set(lines[i + 1].strip().replace("|", "").replace(":", "")) <= {"-"}
        ):
            table_lines = [stripped, lines[i + 1].strip()]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            out.append(render_table(table_lines))
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline_markup(heading.group(2))}</h{level}>")
            i += 1
            continue

        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ordered:
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_markup(ordered.group(1))}</li>")
            i += 1
            continue

        if stripped.startswith("- "):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_markup(stripped[2:])}</li>")
            i += 1
            continue

        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

        paragraph = [stripped]
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not re.match(r"^(#{1,6})\s+", lines[i].strip())
            and not lines[i].strip().startswith(("|", "- "))
            and not re.match(r"^\d+\.\s+", lines[i].strip())
            and lines[i].strip() != "---"
        ):
            paragraph.append(lines[i].strip())
            i += 1
        out.append("<p>" + inline_markup(" ".join(paragraph)) + "</p>")

    if in_ul:
        out.append("</ul>")
    if in_ol:
        out.append("</ol>")

    return "\n".join(out)


def run():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    html_parts = []
    namespace = {"__name__": "__main__"}
    execution_count = 0

    os.chdir(ROOT / "notebooks")

    for index, cell in enumerate(nb.get("cells", []), start=1):
        cell_type = cell.get("cell_type")
        text = source_text(cell)

        if cell_type == "markdown":
            html_parts.append(f'<div class="cell markdown-cell">{render_markdown(text)}</div>')
            continue

        if cell_type != "code":
            continue

        execution_count += 1
        cell["execution_count"] = execution_count
        cell["outputs"] = []

        html_parts.append('<div class="cell code-cell">')
        html_parts.append(
            f'<div class="input-label">In [{execution_count}]:</div>'
            f"<pre><code>{html.escape(text)}</code></pre>"
        )

        stdout = io.StringIO()
        errored = False
        error_text = ""
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stdout):
                exec(compile(text, f"cell_{index}", "exec"), namespace)
        except Exception:
            errored = True
            error_text = traceback.format_exc()

        output_text = stdout.getvalue()
        if output_text:
            cell["outputs"].append(
                {"output_type": "stream", "name": "stdout", "text": output_text.splitlines(keepends=True)}
            )
            html_parts.append(
                f'<div class="output"><div class="output-label">Out [{execution_count}]:</div>'
                f"<pre>{html.escape(output_text)}</pre></div>"
            )

        if errored:
            cell["outputs"].append(
                {
                    "output_type": "error",
                    "ename": "ExecutionError",
                    "evalue": error_text.splitlines()[-1] if error_text else "",
                    "traceback": error_text.splitlines(),
                }
            )
            html_parts.append(
                f'<div class="error"><div class="output-label">Error:</div>'
                f"<pre>{html.escape(error_text)}</pre></div>"
            )

        if "plt" in namespace:
            plt = namespace["plt"]
            for figure_number in plt.get_fignums():
                fig = plt.figure(figure_number)
                buffer = io.BytesIO()
                fig.savefig(buffer, format="png", bbox_inches="tight", dpi=140)
                data = base64.b64encode(buffer.getvalue()).decode("ascii")
                cell["outputs"].append({"output_type": "display_data", "data": {"image/png": data}, "metadata": {}})
                html_parts.append(
                    f'<img class="figure" alt="Notebook output figure" src="data:image/png;base64,{data}"/>'
                )
            plt.close("all")

        html_parts.append("</div>")

        if errored:
            break

    nb.setdefault("metadata", {})["kernelspec"] = {
        "display_name": "Python 3 (.venv)",
        "language": "python",
        "name": "python3",
    }
    nb["metadata"]["language_info"] = {"name": "python"}

    os.chdir(ROOT)
    NB_PATH.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")

    rendered_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Module 1: Short Selling - Executed Notebook</title>
{STYLE}
</head>
<body>
{''.join(html_parts)}
</body>
</html>
"""
    HTML_PATH.write_text(rendered_html, encoding="utf-8")
    print(f"Executed {execution_count} code cells")
    print(f"Wrote {HTML_PATH}")
    print(f"Updated {NB_PATH}")


if __name__ == "__main__":
    run()
