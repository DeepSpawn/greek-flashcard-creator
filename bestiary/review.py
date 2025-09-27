from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import threading
from typing import Dict, List, Tuple

from .model import VocabEntry
from .images import build_prompt


def generate_review_html(out_path: Path, entries: List[VocabEntry], media_dir: Path) -> None:
    def h(s: str) -> str:
        return (
            s.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
    rows = []
    for e in entries:
        img = (Path("media") / f"{e.ascii_basename}.png").as_posix()
        primary = (e.primary_english or "").strip()
        primary_html = primary if primary else "<em>—</em>"
        all_defs = (e.all_definitions or "").strip()
        more_defs_html = (
            f"<details class='defs'><summary>More</summary><div class='all-defs'>{all_defs}</div></details>"
            if all_defs
            else ""
        )
        prompt_display = e.prompt_override or e.prompt_used or build_prompt(e.primary_english or e.greek_nominative)
        # Editable controls
        primary_edit = (
            f"<label>Primary: <input name='primary[{e.ascii_basename}]' value='{h(primary)}' size='18'></label>"
        )
        alldefs_edit = (
            f"<label>All defs:<br><textarea name='alldefs[{e.ascii_basename}]' rows='3' cols='40'>" + h(all_defs) + "</textarea></label>"
        )
        prompt_edit = (
            f"<label>Prompt override:<br><textarea name='prompt[{e.ascii_basename}]' rows='3' cols='50'>" + h(prompt_display) + "</textarea></label>"
        )
        rows.append(
            f"<tr>"
            f"<td class='greek'>{e.greek_nominative}</td>"
            f"<td class='image'><img src='{img}' alt='{e.greek_nominative}' height='96'></td>"
            f"<td class='defs-cell'><div class='primary'>{primary_html}</div>{more_defs_html}</td>"
            f"<td class='edits'>{primary_edit}<br>{alldefs_edit}<br>{prompt_edit}</td>"
            f"<td class='action'><label><input type='checkbox' name='regen' value='{e.ascii_basename}'> Regenerate</label></td>"
            f"</tr>"
        )
    html = f"""
    <!doctype html>
    <html>
    <head>
      <meta charset=\"utf-8\"/>
      <title>Hellenic Bestiary — Review</title>
      <style>
        body {{ font-family: -apple-system, system-ui, sans-serif; margin: 2rem; }}
        table {{ border-collapse: collapse; width: 100%; }}
        td, th {{ border-bottom: 1px solid #ddd; padding: 0.5rem; }}
        img {{ background: #000; }}
        .greek {{ font-size: 1.05rem; font-weight: 600; }}
        .primary {{ font-weight: 500; }}
        .defs summary {{ cursor: pointer; color: #333; margin-top: 0.25rem; }}
        .all-defs {{ font-size: 0.9rem; color: #444; margin-top: 0.25rem; max-width: 48ch; }}
        .edits label {{ display: block; margin: 0.25rem 0; }}
      </style>
    </head>
    <body>
      <h1>Review Generated Images</h1>
      <p>Update translations and prompts as needed. Check any words to regenerate, then click Submit.</p>
      <form method=\"POST\" action=\"/submit\">\n        <table>
          <thead><tr><th>Greek</th><th>Image</th><th>Definition</th><th>Edits</th><th>Action</th></tr></thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
        <p>
          <button type=\"submit\" name=\"finalize\" value=\"0\">Save + Review Again</button>
          <button type=\"submit\" name=\"finalize\" value=\"1\">Finalize and Export</button>
        </p>
      </form>
    </body>
    </html>
    """
    out_path.write_text(html, encoding="utf-8")


class _ReviewHandler(BaseHTTPRequestHandler):
    media_dir: Path = Path("media")
    submitted_values: List[str] = []
    submitted_updates: Dict[str, Dict[str, str]] = {}
    finalize_flag: bool = False
    done_event: threading.Event = threading.Event()

    def do_GET(self):  # noqa: N802
        from urllib.parse import urlparse

        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            review_path = (Path(__file__).resolve().parent.parent / "review.html")
            try:
                content = review_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception as ex:
                data = f"Error reading review.html: {ex}".encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            return

        if parsed.path.startswith("/media/"):
            rel = parsed.path[len("/media/"):]
            file_path = self.media_dir / rel
            if file_path.exists():
                try:
                    data = file_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                except Exception:
                    self.send_error(500)
            else:
                self.send_error(404)
            return

        self.send_error(404)

    def do_POST(self):  # noqa: N802
        from urllib.parse import urlparse, parse_qs

        parsed = urlparse(self.path)
        if parsed.path != "/submit":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = self.rfile.read(length)
            form = parse_qs(data.decode("utf-8"))
            values = form.get("regen", [])
            _ReviewHandler.submitted_values = [v for v in values]
            finalize = form.get("finalize", ["0"])[:1]
            _ReviewHandler.finalize_flag = finalize[0] == "1"
            # Parse updates of the form primary[basename], alldefs[basename], prompt[basename]
            updates: Dict[str, Dict[str, str]] = {}
            for key, vlist in form.items():
                if not vlist:
                    continue
                val = vlist[0]
                if key.startswith("primary[") and key.endswith("]"):
                    k = key[len("primary[") : -1]
                    updates.setdefault(k, {})["primary"] = val
                elif key.startswith("alldefs[") and key.endswith("]"):
                    k = key[len("alldefs[") : -1]
                    updates.setdefault(k, {})["alldefs"] = val
                elif key.startswith("prompt[") and key.endswith("]"):
                    k = key[len("prompt[") : -1]
                    updates.setdefault(k, {})["prompt"] = val
            _ReviewHandler.submitted_updates = updates
            if _ReviewHandler.finalize_flag:
                msg = "<h1>Finalized</h1><p>Export will be created. You can close this tab.</p>"
            else:
                msg = (
                    "<h1>Saved</h1><p>Updates applied. Return to the terminal to continue, or revisit this page to make more edits.</p>"
                )
            body = msg.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        finally:
            _ReviewHandler.done_event.set()


def serve_review_and_get_regen(media_dir: Path, port: int) -> Tuple[List[str], Dict[str, Dict[str, str]], bool]:
    _ReviewHandler.media_dir = media_dir
    _ReviewHandler.submitted_values = []
    _ReviewHandler.submitted_updates = {}
    _ReviewHandler.finalize_flag = False
    _ReviewHandler.done_event = threading.Event()
    server = HTTPServer(("127.0.0.1", port), _ReviewHandler)

    def run():
        try:
            server.serve_forever()
        except Exception:
            pass

    t = threading.Thread(target=run, daemon=True)
    t.start()

    _ReviewHandler.done_event.wait()
    try:
        server.shutdown()
    except Exception:
        pass
    return list(_ReviewHandler.submitted_values), dict(_ReviewHandler.submitted_updates), bool(_ReviewHandler.finalize_flag)
