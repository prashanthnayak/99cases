import os
from pathlib import Path

from dotenv import load_dotenv
from fasthtml.common import *
from monsterui.all import *
from starlette.responses import HTMLResponse

from middleware import before
from routes import register_routes

load_dotenv()

_FAVICON_SVG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='8' fill='%230f172a'/%3E"
    "%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' "
    "font-size='14' font-weight='700' fill='%23ffffff'%3E99%3C/text%3E"
    "%3C/svg%3E"
)

hdrs = (
    Link(rel="icon", type="image/svg+xml", href=_FAVICON_SVG),
    Link(rel="preconnect", href="https://fonts.googleapis.com"),
    Link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=""),
    Link(
        rel="stylesheet",
        href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap",
    ),
    *Theme.slate.headers(mode="light"),
    Link(rel="stylesheet", href="https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css"),
    Script(src="https://code.jquery.com/jquery-3.7.0.min.js"),
    Script(src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"),
    Style(
        """
    :root {
        --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    html, body {
        font-family: var(--font-sans);
        background-color: #f8fafc;
        color: #0f172a;
        -webkit-font-smoothing: antialiased;
    }
    .font-mono-code {
        font-family: var(--font-mono);
        font-size: 0.8125rem;
        letter-spacing: 0.01em;
    }
    .tabular-nums {
        font-variant-numeric: tabular-nums;
    }
    .brand-logo-slate {
        filter: hue-rotate(60deg) saturate(0.85) contrast(1.05);
    }

    /* Clean Slate/Blue DataTables theme */
    .dataTables_wrapper {
        font-size: 0.875rem;
        color: #334155;
    }
    .dataTables_wrapper .dataTables_length,
    .dataTables_wrapper .dataTables_filter {
        margin-bottom: 1rem;
    }
    .dataTables_wrapper .dataTables_length {
        float: left;
    }
    .dataTables_wrapper .dataTables_filter {
        float: right;
    }
    .dataTables_wrapper label {
        color: #475569 !important;
        font-size: 0.8125rem;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }
    .dataTables_wrapper input,
    .dataTables_wrapper select {
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 0.5rem !important;
        padding: 0.375rem 0.625rem !important;
        font-size: 0.8125rem !important;
        transition: border-color 150ms ease, box-shadow 150ms ease;
    }
    .dataTables_wrapper input:focus,
    .dataTables_wrapper select:focus {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
        outline: none !important;
    }
    table.display {
        border-collapse: collapse !important;
        width: 100% !important;
        margin-top: 0.5rem !important;
        margin-bottom: 0.75rem !important;
    }
    table.display thead th {
        background-color: #f8fafc !important;
        color: #475569 !important;
        font-size: 0.7rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        padding: 0.7rem 1.4rem 0.7rem 0.65rem !important;
        border-top: 1px solid #e2e8f0 !important;
        border-bottom: 1px solid #cbd5e1 !important;
        border-left: none !important;
        border-right: none !important;
        white-space: nowrap;
    }
    table.display tbody td {
        padding: 0.75rem 0.65rem !important;
        color: #1e293b !important;
        border-top: none !important;
        border-left: none !important;
        border-right: none !important;
        border-bottom: 1px solid #f1f5f9 !important;
        vertical-align: middle !important;
    }
    table.display tbody tr:hover td {
        background-color: #f8fafc !important;
    }
    table.display tbody tr:last-child td {
        border-bottom: 1px solid #e2e8f0 !important;
    }
    .dataTables_wrapper .dataTables_info {
        color: #64748b !important;
        font-size: 0.8125rem;
        padding-top: 0.65rem !important;
        float: left;
    }
    .dataTables_wrapper .dataTables_paginate {
        float: right;
        padding-top: 0.4rem !important;
        display: flex;
        align-items: center;
        gap: 0.25rem;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button {
        border: 1px solid #e2e8f0 !important;
        border-radius: 0.5rem !important;
        padding: 0.35rem 0.7rem !important;
        background: #ffffff !important;
        color: #334155 !important;
        font-size: 0.8125rem !important;
        font-weight: 500;
        cursor: pointer;
        text-decoration: none !important;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button:hover:not(.disabled) {
        background: #f1f5f9 !important;
        border-color: #cbd5e1 !important;
        color: #0f172a !important;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button.current {
        background: #2563eb !important;
        border-color: #2563eb !important;
        color: #ffffff !important;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button.disabled {
        opacity: 0.45;
        cursor: default;
    }
    .dataTables_wrapper::after {
        content: "";
        display: table;
        clear: both;
    }
    @media (max-width: 768px) {
        .dataTables_wrapper .dataTables_length,
        .dataTables_wrapper .dataTables_filter,
        .dataTables_wrapper .dataTables_info,
        .dataTables_wrapper .dataTables_paginate {
            float: none;
            text-align: left;
            margin-bottom: 0.5rem;
        }
    }
"""
    ),
    Script(
        """
/* document exists in <head>; document.body is often null here, so never use body for this. */
document.addEventListener('htmx:configRequest', function (ev) {
  var m = document.querySelector('meta[name="csrf-token"]');
  if (m && m.content) {
    ev.detail.headers['X-CSRF-Token'] = m.content;
  }
});
function toggleMobileNav() {
  var el = document.getElementById('mobile-nav-drawer');
  if (el) el.classList.toggle('hidden');
}
"""
    ),
)

bware = Beforeware(before, skip=["/favicon.ico", "/shri.png"])

_APP_DIR = Path(__file__).resolve().parent


async def not_found(request, exc):
    return HTMLResponse(
        """<!DOCTYPE html><html><head><title>404 — 99Cases</title></head>
<body style="font-family:Inter,system-ui,sans-serif;background:#f8fafc;color:#0f172a;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
<div style="background:#fff;border:1px solid #e2e8f0;border-radius:1rem;padding:2.5rem 3rem;text-align:center;box-shadow:0 1px 3px rgba(15,23,42,.06);max-width:26rem;">
<p style="font-size:0.75rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#2563eb;margin:0;">Error 404</p>
<h1 style="font-size:1.5rem;font-weight:700;margin:0.5rem 0;">Page not found</h1>
<p style="color:#64748b;font-size:0.9rem;margin:0 0 1.5rem;">The page you're looking for doesn't exist.</p>
<a href="/dashboard" style="display:inline-block;background:#2563eb;color:#fff;text-decoration:none;font-weight:500;font-size:0.875rem;padding:0.625rem 1.25rem;border-radius:0.5rem;">Go to Dashboard</a>
</div></body></html>""",
        status_code=404,
    )


async def server_error(request, exc):
    return HTMLResponse(
        """<!DOCTYPE html><html><head><title>500 — 99Cases</title></head>
<body style="font-family:Inter,system-ui,sans-serif;background:#f8fafc;color:#0f172a;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
<div style="background:#fff;border:1px solid #e2e8f0;border-radius:1rem;padding:2.5rem 3rem;text-align:center;box-shadow:0 1px 3px rgba(15,23,42,.06);max-width:26rem;">
<p style="font-size:0.75rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#dc2626;margin:0;">Error 500</p>
<h1 style="font-size:1.5rem;font-weight:700;margin:0.5rem 0;">Something went wrong</h1>
<p style="color:#64748b;font-size:0.9rem;margin:0 0 1.5rem;">An unexpected error occurred. Please try again.</p>
<a href="/dashboard" style="display:inline-block;background:#2563eb;color:#fff;text-decoration:none;font-weight:500;font-size:0.875rem;padding:0.625rem 1.25rem;border-radius:0.5rem;">Go to Dashboard</a>
</div></body></html>""",
        status_code=500,
    )


# Session signing: fast_app has no "sess_secret" kwarg (it was ignored). Use SESSION_SECRET
# from the environment, otherwise a stable .sesskey next to this app — not cwd (cwd changes
# break cookies and look like "all data vanished" after restart).
# FastHTML 0.13+: register handlers via exception_handlers= (not @app.exception_handler).
app, rt = fast_app(
    hdrs=hdrs,
    before=bware,
    secret_key=os.getenv("SESSION_SECRET"),
    key_fname=str(_APP_DIR / ".sesskey"),
    exception_handlers={404: not_found, 500: server_error},
)

register_routes(rt)


if __name__ == "__main__":
    serve(port=8003, host="0.0.0.0")
