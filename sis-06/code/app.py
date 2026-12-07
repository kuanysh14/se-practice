
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from loan_logic import CATALOG, check_loan

HOST = "127.0.0.1"
PORT = 8000


def render_page(form_values=None, decision=None) -> str:
    vals = form_values or {
        "item_id": "CAM-01",
        "quantity": "1",
        "loan_days": "7",
        "active_loans": "0",
        "borrower_note": "",
    }
    catalog_rows = "".join(
        f"<tr><td>{cid}</td><td>{info['name']}</td><td>{info['stock']}</td></tr>"
        for cid, info in CATALOG.items()
    )
    result_html = ""
    esc = lambda v: html.escape(str(v), quote=True)
    if decision is not None:
        badge_color = "#15803d" if decision.status == "APPROVED" else "#b91c1c"
        note_val = vals.get("borrower_note", "")
        note_line = f"<p><strong>Note:</strong> {esc(note_val)}</p>" if note_val else ""
        extra = (
            f"<p><strong>Remaining stock:</strong> {decision.remaining_stock} | "
            f"<strong>Due in:</strong> {decision.due_in_days} day(s)</p>"
            if decision.status == "APPROVED"
            else ""
        )
        result_html = f"""
        <div style="margin-top:18px;padding:14px;border-radius:8px;border:2px solid {badge_color};background:#f8fafc;">
          <h2 style="margin:0 0 8px 0;color:{badge_color};">{esc(decision.status)} ({esc(decision.reason_code)})</h2>
          <p>{esc(decision.message)}</p>
          {extra}
          {note_line}
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Campus Equipment Loan Checker</title>
  <style>
    body {{ font-family: Segoe UI, Arial, sans-serif; max-width: 720px; margin: 32px auto; padding: 0 16px; color: #0f172a; }}
    table {{ width: 100%; border-collapse: collapse; margin-bottom: 18px; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 8px; text-align: left; }}
    th {{ background: #f1f5f9; }}
    label {{ display: block; margin-top: 10px; font-weight: 600; }}
    input {{ width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }}
    button {{ margin-top: 16px; padding: 10px 18px; background: #2563eb; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-size: 15px; }}
  </style>
</head>
<body>
  <h1>Campus Equipment Loan Checker</h1>
  <p>Check eligibility before borrowing lab equipment (max 2 active loans, 1–14 days, 1–5 units).</p>
  <table>
    <thead><tr><th>Item ID</th><th>Equipment</th><th>Available Stock</th></tr></thead>
    <tbody>{catalog_rows}</tbody>
  </table>
  <form method="POST" action="/">
    <label>Item ID <input name="item_id" value="{esc(vals.get('item_id', ''))}"></label>
    <label>Quantity (1–5) <input name="quantity" value="{esc(vals.get('quantity', ''))}"></label>
    <label>Loan Days (1–14) <input name="loan_days" value="{esc(vals.get('loan_days', ''))}"></label>
    <label>Borrower Active Loans (0–3) <input name="active_loans" value="{esc(vals.get('active_loans', ''))}"></label>
    <label>Borrower Note (optional, max 80 chars) <input name="borrower_note" value="{esc(vals.get('borrower_note', ''))}"></label>
    <button type="submit">Check Loan Eligibility</button>
  </form>
  {result_html}
</body>
</html>"""


class LoanHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        parsed = parse_qs(raw, keep_blank_values=True)
        vals = {k: parsed.get(k, [""])[0] for k in ("item_id", "quantity", "loan_days", "active_loans", "borrower_note")}
        decision = check_loan(**vals)
        body = render_page(vals, decision).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Serving Campus Equipment Loan Checker on http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), LoanHandler).serve_forever()
