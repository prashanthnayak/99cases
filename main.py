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
    "%3Crect width='32' height='32' rx='8' fill='%231c1917'/%3E"
    "%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' "
    "font-size='14' font-weight='700' fill='%23faf9f7'%3E99%3C/text%3E"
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
    *Theme.stone.headers(mode="light"),
    Link(rel="stylesheet", href="https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css"),
    Script(src="https://code.jquery.com/jquery-3.7.0.min.js"),
    Script(src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"),
    Style(
        """
    :root {
        --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
        --bg-canvas: #faf9f7;
        --bg-sidebar: #f3f2ee;
        --bg-surface: #ffffff;
        --bg-subtle: #f7f6f2;
        --border-hairline: #e5e2dc;
        --border-control: #d6d3cd;
        --ink-primary: #18181b;
        --ink-secondary: #57534e;
        --ink-muted: #78716c;
        --cta-bg: #1c1917;
        --cta-hover: #292524;
        --brand-emerald: #0f6b4c;
        --brand-emerald-hover: #0a5239;
        --brand-emerald-tint: #ecf7f2;
    }
    html, body {
        font-family: var(--font-sans);
        background-color: var(--bg-canvas) !important;
        color: var(--ink-primary);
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

    /* Unified Mercury/Attio-inspired shell surfaces */
    .app-canvas {
        background-color: var(--bg-canvas);
    }
    .app-sidebar {
        background-color: var(--bg-sidebar);
        border-color: var(--border-hairline);
    }
    .app-topbar {
        background-color: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-hairline);
    }
    .app-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 0.75rem;
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.04);
    }
    .app-card-divider {
        border-color: #f0eee9;
    }
    .app-pill-date {
        background-color: var(--bg-sidebar);
        border: 1px solid var(--border-hairline);
        color: var(--ink-secondary);
    }
    .app-banner-notice {
        background-color: var(--bg-sidebar);
        border: 1px solid var(--border-control);
        border-left: 3px solid var(--cta-bg);
        border-radius: 0.5rem;
        color: var(--ink-primary);
    }
    .app-banner-success {
        background-color: var(--brand-emerald-tint);
        border: 1px solid #c6e6d7;
        border-left: 3px solid var(--brand-emerald);
        border-radius: 0.5rem;
        color: var(--ink-primary);
    }
    .app-input {
        width: 100%;
        border-radius: 0.5rem;
        border: 1px solid var(--border-control);
        background-color: var(--bg-surface);
        padding: 0.5625rem 0.875rem;
        font-size: 0.875rem;
        color: var(--ink-primary);
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.03);
        transition: border-color 150ms ease, box-shadow 150ms ease;
    }
    .app-input::placeholder {
        color: #78716c;
    }
    .app-input:focus {
        border-color: var(--brand-emerald);
        box-shadow: 0 0 0 3px rgba(15, 107, 76, 0.14);
        outline: none;
    }
    .app-btn-primary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 0.5rem;
        background-color: var(--cta-bg);
        color: #faf9f7;
        padding: 0.5625rem 1.125rem;
        font-size: 0.875rem;
        font-weight: 500;
        border: 1px solid var(--cta-bg);
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.12);
        transition: background-color 150ms ease, box-shadow 150ms ease;
        cursor: pointer;
    }
    .app-btn-primary:hover {
        background-color: var(--cta-hover);
    }
    .app-btn-primary:focus {
        outline: none;
        box-shadow: 0 0 0 3px rgba(28, 25, 23, 0.2);
    }
    .app-btn-secondary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 0.5rem;
        background-color: var(--bg-surface);
        color: var(--ink-secondary);
        padding: 0.5625rem 1rem;
        font-size: 0.875rem;
        font-weight: 500;
        border: 1px solid var(--border-control);
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.03);
        transition: background-color 150ms ease, color 150ms ease, border-color 150ms ease;
        cursor: pointer;
    }
    .app-btn-secondary:hover {
        background-color: var(--bg-subtle);
        color: var(--ink-primary);
        border-color: #c5c0b8;
    }
    .nav-item-active {
        background-color: var(--bg-surface);
        color: var(--ink-primary);
        font-weight: 600;
        border: 1px solid var(--border-hairline);
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.05);
    }
    .nav-item-active svg {
        color: var(--brand-emerald);
    }
    .nav-item-idle {
        color: var(--ink-secondary);
        border: 1px solid transparent;
    }
    .nav-item-idle svg {
        color: var(--ink-muted);
    }
    .nav-item-idle:hover {
        background-color: #eae8e2;
        color: var(--ink-primary);
    }
    .nav-item-idle:hover svg {
        color: var(--ink-primary);
    }
    .cnr-link {
        color: var(--brand-emerald);
        font-weight: 500;
        text-decoration: none;
    }
    .cnr-link:hover {
        color: var(--brand-emerald-hover);
        text-decoration: underline;
    }
    .refresh-btn-enabled {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 0.45rem;
        background-color: #44403c;
        color: #faf9f7;
        border: 1px solid #44403c;
        padding: 0.3125rem 0.75rem;
        font-size: 0.75rem;
        font-weight: 500;
        white-space: nowrap;
        box-shadow: 0 1px 2px rgba(24, 24, 27, 0.08);
        transition: background-color 150ms ease, border-color 150ms ease, box-shadow 150ms ease;
        cursor: pointer;
    }
    .refresh-btn-enabled:hover {
        background-color: #292524;
        border-color: #292524;
    }
    .refresh-btn-enabled:focus {
        outline: none;
        box-shadow: 0 0 0 3px rgba(68, 64, 60, 0.2);
    }
    .refresh-btn-disabled {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 0.45rem;
        background-color: var(--bg-sidebar);
        color: #8c857d;
        border: 1px solid var(--border-hairline);
        padding: 0.3125rem 0.75rem;
        font-size: 0.75rem;
        font-weight: 500;
        white-space: nowrap;
        cursor: not-allowed;
    }

    /* Unified Warm-Editorial DataTables theme */
    .dataTables_wrapper {
        font-size: 0.875rem;
        color: var(--ink-secondary);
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
        color: var(--ink-muted) !important;
        font-size: 0.8125rem;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }
    .dataTables_wrapper input,
    .dataTables_wrapper select {
        background: var(--bg-surface) !important;
        color: var(--ink-primary) !important;
        border: 1px solid var(--border-control) !important;
        border-radius: 0.5rem !important;
        padding: 0.375rem 0.625rem !important;
        font-size: 0.8125rem !important;
        transition: border-color 150ms ease, box-shadow 150ms ease;
    }
    .dataTables_wrapper input:focus,
    .dataTables_wrapper select:focus {
        border-color: var(--brand-emerald) !important;
        box-shadow: 0 0 0 3px rgba(15, 107, 76, 0.14) !important;
        outline: none !important;
    }
    table.display {
        border-collapse: collapse !important;
        width: 100% !important;
        margin-top: 0.5rem !important;
        margin-bottom: 0.75rem !important;
    }
    table.display thead th {
        background-color: var(--bg-subtle) !important;
        color: var(--ink-muted) !important;
        font-size: 0.6875rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        padding: 0.7rem 1.4rem 0.7rem 0.65rem !important;
        border-top: 1px solid var(--border-hairline) !important;
        border-bottom: 1px solid var(--border-hairline) !important;
        border-left: none !important;
        border-right: none !important;
        white-space: nowrap;
    }
    table.display tbody td {
        padding: 0.75rem 0.65rem !important;
        color: var(--ink-primary) !important;
        border-top: none !important;
        border-left: none !important;
        border-right: none !important;
        border-bottom: 1px solid #f1efea !important;
        vertical-align: middle !important;
    }
    table.display tbody tr:hover td {
        background-color: var(--bg-canvas) !important;
    }
    table.display tbody tr:last-child td {
        border-bottom: 1px solid var(--border-hairline) !important;
    }
    .dataTables_wrapper .dataTables_info {
        color: var(--ink-muted) !important;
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
        border: 1px solid var(--border-hairline) !important;
        border-radius: 0.5rem !important;
        padding: 0.35rem 0.7rem !important;
        background: var(--bg-surface) !important;
        color: var(--ink-secondary) !important;
        font-size: 0.8125rem !important;
        font-weight: 500;
        cursor: pointer;
        text-decoration: none !important;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button:hover:not(.disabled) {
        background: var(--bg-sidebar) !important;
        border-color: var(--border-control) !important;
        color: var(--ink-primary) !important;
    }
    .dataTables_wrapper .dataTables_paginate .paginate_button.current {
        background: var(--cta-bg) !important;
        border-color: var(--cta-bg) !important;
        color: #faf9f7 !important;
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
<body style="font-family:Inter,system-ui,sans-serif;background:#faf9f7;color:#18181b;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
<div style="background:#fff;border:1px solid #e5e2dc;border-radius:1rem;padding:2.5rem 3rem;text-align:center;box-shadow:0 4px 20px rgba(24,24,27,.05);max-width:26rem;">
<p style="font-size:0.75rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#0f6b4c;margin:0;">Error 404</p>
<h1 style="font-size:1.5rem;font-weight:700;margin:0.5rem 0;">Page not found</h1>
<p style="color:#78716c;font-size:0.9rem;margin:0 0 1.5rem;">The page you're looking for doesn't exist.</p>
<a href="/dashboard" style="display:inline-block;background:#1c1917;color:#faf9f7;text-decoration:none;font-weight:500;font-size:0.875rem;padding:0.625rem 1.25rem;border-radius:0.5rem;">Go to Dashboard</a>
</div></body></html>""",
        status_code=404,
    )


async def server_error(request, exc):
    return HTMLResponse(
        """<!DOCTYPE html><html><head><title>500 — 99Cases</title></head>
<body style="font-family:Inter,system-ui,sans-serif;background:#faf9f7;color:#18181b;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
<div style="background:#fff;border:1px solid #e5e2dc;border-radius:1rem;padding:2.5rem 3rem;text-align:center;box-shadow:0 4px 20px rgba(24,24,27,.05);max-width:26rem;">
<p style="font-size:0.75rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#57534e;margin:0;">Error 500</p>
<h1 style="font-size:1.5rem;font-weight:700;margin:0.5rem 0;">Something went wrong</h1>
<p style="color:#78716c;font-size:0.9rem;margin:0 0 1.5rem;">An unexpected error occurred. Please try again.</p>
<a href="/dashboard" style="display:inline-block;background:#1c1917;color:#faf9f7;text-decoration:none;font-weight:500;font-size:0.875rem;padding:0.625rem 1.25rem;border-radius:0.5rem;">Go to Dashboard</a>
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
