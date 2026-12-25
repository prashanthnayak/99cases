import json

from fasthtml.common import *
from monsterui.all import *

from date_normalize import hearing_due_or_crossed, today_court_str

_lbl = "block text-sm font-medium text-stone-700 mb-1"
_inp = "app-input"
_btn_primary = "app-btn-primary"
_btn_secondary = "app-btn-secondary"

_NAV_ICONS = {
    "/dashboard": (
        '<svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">'
        '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/>'
        '<rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>'
    ),
    "/case": (
        '<svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">'
        '<path stroke-linecap="round" stroke-linejoin="round" d="M12 4.5v15m7.5-7.5h-15"/></svg>'
    ),
    "/client_details": (
        '<svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">'
        '<path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15z"/></svg>'
    ),
    "/appointments": (
        '<svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">'
        '<path stroke-linecap="round" stroke-linejoin="round" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2z"/></svg>'
    ),
}

_PAGE_TITLES = {
    "/dashboard": "Dashboard",
    "/case": "Add Case",
    "/client_details": "Clients",
    "/appointments": "Appointments",
}


def MonsterForm1(cnr_prefill: str = ""):
    return Div(
        Div(
            H2("Add Case", cls="text-xl font-semibold text-stone-900 tracking-tight"),
            P(
                "Enter a 16-character eCourts CNR number to fetch case details.",
                cls="text-sm text-stone-500 mt-1",
            ),
            cls="mb-5",
        ),
        Div(
            Div(
                LabelInput(
                    "CNR Number",
                    id="cnr-inp",
                    name="cnr",
                    value=cnr_prefill,
                    placeholder="e.g. KAUP050003552024",
                    lbl_cls=_lbl,
                    input_cls=f"{_inp} font-mono-code uppercase",
                    required=True,
                ),
                cls="flex-1 max-w-md",
            ),
            Div(
                Button(
                    "Fetch",
                    hx_post="/fetchcase",
                    hx_include="[name='cnr']",
                    hx_target="#case-entry",
                    hx_indicator="#spinner",
                    cls=_btn_primary,
                ),
                Div(
                    Loading(cls=(LoadingT.spinner, LoadingT.md), htmx_indicator=True),
                    cls="ml-2",
                    id="spinner",
                ),
                cls="flex items-center",
            ),
            cls="flex flex-col sm:flex-row sm:items-end gap-3",
        ),
        cls="app-card p-6",
        id="monsterform1",
    )


def MonsterForm(case):
    fcnr = case.get("cnr", "")
    fregno = case.get("registration_number", "")
    fcourt = case.get("court_name", "")
    fcasetype = case.get("case_type", "")
    fsubstage = case.get("sub_stage", "")
    ffilingdate = case.get("filing_date") or case.get("registration_date", "")
    fnexthearingdate = case.get("next_hearing_date", "")
    fcasestage = case.get("case_stage", "")
    fhistorylist = case.get("case_history", [])
    return Div(
        Div(
            H2("Case Details", cls="text-lg font-semibold text-stone-900"),
            P("Review the fetched details and add client contact information before saving.", cls="text-sm text-stone-500 mt-0.5"),
            cls="mb-5 pb-4 border-b app-card-divider",
        ),
        Div(id="savecase-errors", cls="min-h-0"),
        Form(
            Input(type="hidden", name="history_list", value=json.dumps(fhistorylist, indent=4)),
            Div(
                LabelInput("CNR Number", id="cnr", name="cnr", value=fcnr, required=True, lbl_cls=_lbl, input_cls=f"{_inp} font-mono-code"),
                LabelInput("Case Title", id="case_title", name="case_title", required=True, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Client Name", id="client_name", name="client_name", required=True, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Phone", id="phone", name="phone", placeholder="10-digit mobile", required=True, lbl_cls=_lbl, input_cls=f"{_inp} tabular-nums"),
                LabelInput("Email", id="email", name="email", placeholder="client@example.com", required=True, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Reg No.", id="regno", name="regno", value=fregno, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Case Type", id="ctype", name="ctype", value=fcasetype, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Court", id="court", name="court", value=fcourt, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Filing Date", id="filing", name="filing", value=ffilingdate, placeholder="DD-MM-YYYY", lbl_cls=_lbl, input_cls=f"{_inp} tabular-nums"),
                LabelInput(
                    "Next Hearing Date",
                    id="next_hearing_date",
                    name="next_hearing_date",
                    value=fnexthearingdate,
                    placeholder="DD-MM-YYYY",
                    required=True,
                    lbl_cls=_lbl,
                    input_cls=f"{_inp} tabular-nums",
                ),
                LabelInput("Case Stage", id="case_stage", name="case_stage", value=fcasestage, lbl_cls=_lbl, input_cls=_inp),
                LabelInput("Sub Stage", id="sub_stage", name="sub_stage", value=fsubstage, lbl_cls=_lbl, input_cls=_inp),
                cls="grid grid-cols-1 md:grid-cols-3 gap-4",
            ),
            Div(
                Button("Save Case", type="submit", cls=_btn_primary),
                cls="flex justify-end mt-6 pt-5 border-t app-card-divider",
            ),
            hx_post="/savecase",
            hx_target="#savecase-errors",
            hx_swap="innerHTML",
            hx_disabled_elt='button[type="submit"]',
        ),
        cls="space-y-4 p-6 app-card",
        id="result",
    )


def refresh_button(case_id: int, next_hearing_date: str):
    if not hearing_due_or_crossed(next_hearing_date):
        return Button(
            "Refresh",
            type="button",
            disabled=True,
            aria_disabled="true",
            title="Refresh is enabled once the next hearing date is reached or passed",
            cls="refresh-btn-disabled",
        )
    return Button(
        "Refresh",
        type="button",
        title="Refresh this case from eCourts",
        hx_post="/refresh_case",
        hx_vals=json.dumps({"case_id": int(case_id)}),
        hx_target="#refresh-panel",
        hx_swap="innerHTML",
        cls="refresh-btn-enabled",
    )


def manual_refresh_form(case: dict, message: str):
    return Div(
        error_banner(message, dismiss=False),
        P(
            f"Update {case.get('cnr_number') or 'this case'} from the cause list or papers.",
            cls="text-sm text-stone-600 mb-4",
        ),
        Form(
            Input(type="hidden", name="case_id", value=str(case["id"])),
            Div(
                LabelInput(
                    "Next Hearing Date",
                    id="manual_next_hearing",
                    name="next_hearing_date",
                    value=case.get("next_hearing_date") or "",
                    placeholder="DD-MM-YYYY",
                    required=True,
                    lbl_cls=_lbl,
                    input_cls=f"{_inp} tabular-nums",
                ),
                LabelInput(
                    "Case Stage",
                    id="manual_case_stage",
                    name="case_stage",
                    value=case.get("case_stage") or "",
                    lbl_cls=_lbl,
                    input_cls=_inp,
                ),
                LabelInput(
                    "Sub Stage",
                    id="manual_sub_stage",
                    name="sub_stage",
                    value=case.get("sub_stage") or "",
                    lbl_cls=_lbl,
                    input_cls=_inp,
                ),
                cls="grid grid-cols-1 md:grid-cols-3 gap-4",
            ),
            Div(
                Button("Save update", type="submit", cls=_btn_primary),
                cls="flex justify-end mt-5 pt-4 border-t app-card-divider",
            ),
            hx_post="/manual_refresh_case",
            hx_target="#refresh-panel",
            hx_swap="innerHTML",
        ),
        cls="p-6 app-card",
        id="manual-refresh-form",
    )


def ClientDetails(cnr_prefill: str = ""):
    return Div(
        Div(
            H2("Clients & Case History", cls="text-xl font-semibold text-stone-900 tracking-tight"),
            P(
                "Look up a saved case and its hearing history by CNR number.",
                cls="text-sm text-stone-500 mt-1",
            ),
            cls="mb-5",
        ),
        Div(
            Div(
                LabelInput(
                    "CNR Number",
                    id="cnr-inp",
                    name="cnr",
                    value=cnr_prefill,
                    placeholder="e.g. KAUP050003552024",
                    lbl_cls=_lbl,
                    input_cls=f"{_inp} font-mono-code uppercase",
                    required=True,
                ),
                cls="flex-1 max-w-md",
            ),
            Div(
                Button(
                    "Fetch",
                    hx_post="/dbfetchcase",
                    hx_include="[name='cnr']",
                    hx_target="#case-results",
                    cls=_btn_primary,
                ),
                cls="flex items-center",
            ),
            cls="flex flex-col sm:flex-row sm:items-end gap-3",
        ),
        id="client-search",
        cls="app-card p-6",
    )


def page_headers(request):
    return Header(
        Div(
            Div(
                Button(
                    NotStr(
                        '<svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">'
                        '<path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h16M4 18h16"/></svg>'
                    ),
                    type="button",
                    onclick="toggleMobileNav()",
                    aria_label="Toggle navigation",
                    cls="md:hidden inline-flex items-center justify-center rounded-lg border border-stone-200 p-2 text-stone-600 hover:bg-stone-100",
                ),
                cls="flex items-center min-w-0",
            ),
            Div(
                Span(
                    f"IST · {today_court_str()}",
                    cls="hidden sm:inline-flex items-center rounded-full app-pill-date px-3 py-1 text-xs font-medium tabular-nums",
                ),
                Button(
                    "Logout",
                    type="button",
                    cls="app-btn-secondary !py-1.5 !px-3.5 !text-sm",
                    hx_post="/logout",
                    hx_swap="none",
                ),
                cls="flex items-center gap-3 shrink-0",
            ),
            cls="flex items-center justify-between gap-4 w-full",
        ),
        cls="app-topbar h-16 px-4 sm:px-8 flex items-center sticky top-0 z-20",
    )


def company_title():
    return Div(
        Div(
            Div(
                Img(src="/shri.png", alt="99Cases logo", cls="w-7 h-7 object-contain"),
                cls="w-9 h-9 rounded-lg bg-white border border-stone-200/90 flex items-center justify-center shrink-0 shadow-xs",
            ),
            Div(
                H1("99Cases", cls="text-[15px] font-bold text-stone-900 tracking-tight leading-tight"),
                P("Legal Case Management", cls="text-[11px] text-stone-500 leading-tight mt-0.5"),
                cls="min-w-0",
            ),
            cls="flex items-center gap-2.5",
        ),
        cls="h-16 px-4 flex items-center border-b border-stone-200/80",
    )


def _login_chakra():
    # Trace the nine triangles of shri.png, then reveal the original artwork.
    return Div(
        NotStr("""
            <svg viewBox="-380 -380 760 760" stroke="currentColor" fill="none"
                 stroke-width="9" stroke-linejoin="round">
              <circle r="365" pathLength="1"/>
              <path d="M0 -360 L350 90 H-350 Z M0 -257 L260 172 H-260 Z
                       M0 -161 L195 255 H-195 Z M0 -90 L75 41 H-75 Z
                       M0 360 L350 -90 H-350 Z M0 255 L253 -161 H-253 Z
                       M0 172 L124 -52 H-124 Z M0 90 L96 -12 H-96 Z
                       M0 41 L228 -257 H-228 Z"/>
            </svg>
        """),
        Img(src="/shri.png", alt=""),
        cls="login-chakra",
        aria_hidden="true",
    )


def login_page(csrf_token: str):
    return (
        Title("Login — 99Cases"),
        Div(
            Meta(name="csrf-token", content=csrf_token),
            Style(
                """
    body { margin: 0; }
    .login-backdrop {
        display: grid;
        place-items: center;
        min-height: 100vh;
        min-height: 100svh;
        padding: 1.5rem 1rem;
        background: radial-gradient(ellipse at 50% 25%, #edf5ef, transparent 65%), var(--bg-canvas);
    }
    .login-chakra {
        position: relative;
        width: 4.5rem;
        aspect-ratio: 1;
        margin: 0 auto 1rem;
        color: var(--brand-emerald);
        overflow: hidden;
    }
    .login-chakra img {
        position: absolute;
        /* Crop the PNG's white margins to align with the SVG. */
        inset: -13%;
        width: 126%;
        max-width: none;
        height: 126%;
        object-fit: cover;
        object-position: top;
    }
    .login-chakra svg { opacity: 0; }
    @media (prefers-reduced-motion: no-preference) {
        .login-chakra svg { animation: chakra-outline 3s ease-in-out; }
        .login-chakra circle { --length: 1; }
        .login-chakra path { --length: 1900; }
        .login-chakra :is(circle, path) {
            stroke-dasharray: var(--length);
            animation: chakra-trace 2s ease-in-out;
        }
        .login-chakra img { animation: chakra-fill 3s ease-in-out; }
    }
    @keyframes chakra-outline {
        0%, 65% { opacity: 1; }
    }
    @keyframes chakra-trace {
        from { stroke-dashoffset: var(--length); }
    }
    @keyframes chakra-fill {
        0%, 55% { opacity: .12; }
    }
    .login-card {
        width: min(100%, 26rem);
        padding: clamp(1.5rem, 5vw, 2.5rem);
        background-color: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 1rem;
        box-shadow: 0 12px 36px rgba(16, 64, 45, .06), 0 2px 4px rgba(16, 64, 45, .03);
    }
    .login-card .app-input, .login-card .app-btn-primary { height: 2.875rem; }
    @media (max-width: 640px) {
        .login-card .app-input { font-size: 1rem; }
    }
"""
            ),
            Main(
                Div(
                    _login_chakra(),
                    H1("99Cases", cls="text-3xl font-bold text-stone-900 tracking-tight"),
                    P("Legal Case Management", cls="text-stone-600 mt-1 text-sm"),
                    cls="text-center mb-8",
                ),
                Form(
                    Div(id="error-msg", role="alert"),
                    Div(
                        LabelInput(
                            "Username",
                            name="username",
                            id="username",
                            autocomplete="username",
                            placeholder="Enter your username",
                            lbl_cls=_lbl,
                            input_cls=_inp,
                        ),
                        LabelInput(
                            "Password",
                            name="password",
                            id="password",
                            type="password",
                            autocomplete="current-password",
                            placeholder="Enter your password",
                            lbl_cls=_lbl,
                            input_cls=_inp,
                        ),
                        cls="space-y-5",
                    ),
                    Button(
                        "Login",
                        NotStr(
                            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true" '
                            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
                            '<path d="M4 12h16m-6-6 6 6-6 6"/></svg>'
                        ),
                        type="submit",
                        cls=f"{_btn_primary} w-full gap-2 mt-7",
                    ),
                    hx_post="/login",
                    hx_target="#error-msg",
                    hx_headers=json.dumps({"X-CSRF-Token": csrf_token}),
                ),
                cls="login-card",
            ),
            cls="login-backdrop",
        ),
    )


def ex_card3(total_cases: int, hearings_today: int, appointments_today: int):
    def dash_card(name, value, accent_cls="text-stone-900"):
        return Div(
            P(name, cls="text-[11px] font-semibold uppercase tracking-wider text-stone-500"),
            P(str(value), cls=f"text-3xl font-semibold tracking-tight tabular-nums mt-2 {accent_cls}"),
            cls="app-card px-5 py-4",
        )

    team = [
        dash_card("Total Cases", total_cases),
        dash_card("Hearings Today", hearings_today),
        dash_card("Appointments Today", appointments_today),
    ]
    return Div(*team, cls="grid grid-cols-1 sm:grid-cols-3 gap-4")


def data_table(
    headers,
    rows,
    table_id="myTable",
    *,
    title: str = "",
    subtitle: str = "",
    non_sortable_last: bool = False,
):
    # Destroy any previous DataTables instance on this id (same id can reappear after HTMX swaps).
    sid = json.dumps(table_id)
    opts = '{"columnDefs": [{"orderable": false, "targets": -1}]}' if non_sortable_last else "{}"
    init_js = f"""
(function() {{
  var $ = window.jQuery;
  if (!$ || !$.fn.DataTable) return;
  var sel = '#' + {sid};
  var $t = $(sel);
  if (!$t.length) return;
  if ($.fn.dataTable.isDataTable(sel)) {{
    $t.DataTable().destroy(true);
  }}
  $t.DataTable({opts});
}})();
"""
    card_head = (
        Div(
            H3(title, cls="text-base font-semibold text-stone-900"),
            P(subtitle, cls="text-xs text-stone-500 mt-0.5") if subtitle else None,
            cls="px-6 pt-5 pb-3 border-b app-card-divider",
        )
        if title
        else None
    )
    return Div(
        card_head,
        Div(
            Table(
                Thead(Tr(*[Th(h) for h in headers])),
                Tbody(*[Tr(*[Td(cell) for cell in row]) for row in rows]),
                id=table_id,
                cls="display",
                style="width: 100%;",
            ),
            cls="p-5 overflow-x-auto",
        ),
        Script(init_js),
        cls="app-card overflow-hidden",
    )


def _flash_dismiss_attrs():
    return dict(
        hx_get="/hx_empty",
        hx_trigger="revealed delay:5s once",
        hx_swap="outerHTML",
    )


def error_banner(msg: str, *, dismiss: bool = True):
    cls = "app-banner-notice px-4 py-3 mb-4"
    extra = _flash_dismiss_attrs() if dismiss else {}
    return Div(P(msg, cls="text-stone-900 text-sm font-medium"), cls=cls, **extra)


def success_banner(msg: str, *, dismiss: bool = True):
    cls = "app-banner-success px-4 py-3 mb-4"
    extra = _flash_dismiss_attrs() if dismiss else {}
    return Div(P(msg, cls="text-stone-900 text-sm font-medium"), cls=cls, **extra)


def AppointmentForm():
    return Form(
        Div(
            LabelInput(
                "Event title",
                id="ev_title",
                name="event_title",
                placeholder="e.g. Client conference",
                required=True,
                lbl_cls=_lbl,
                input_cls=_inp,
            ),
            LabelInput(
                "Event date",
                id="ev_date",
                name="event_date",
                placeholder="DD-MM-YYYY",
                required=True,
                lbl_cls=_lbl,
                input_cls=f"{_inp} tabular-nums",
            ),
            LabelInput(
                "Place",
                id="ev_place",
                name="event_type",
                placeholder="e.g. Office, court building",
                required=True,
                lbl_cls=_lbl,
                input_cls=_inp,
            ),
            cls="grid grid-cols-1 md:grid-cols-3 gap-4",
        ),
        Div(
            LabelInput(
                "Notes (optional)",
                id="ev_notes",
                name="notes",
                placeholder="Brief preparation notes",
                lbl_cls=_lbl,
                input_cls=_inp,
            ),
            cls="mt-4",
        ),
        Div(
            Button(
                "Cancel",
                type="button",
                cls=_btn_secondary,
                hx_get="/appointment_form_clear",
                hx_target="#appointment-form-slot",
                hx_swap="innerHTML",
            ),
            Button(
                "Save appointment",
                type="submit",
                cls=_btn_primary,
            ),
            cls="flex flex-wrap justify-end gap-3 mt-6 pt-5 border-t app-card-divider",
        ),
        cls="space-y-1",
        hx_post="/save_appointment",
        hx_target="#appointments-panel",
        hx_swap="outerHTML",
    )


def appointment_form_card():
    return Div(
        Div(
            H3("New appointment", cls="text-lg font-semibold text-stone-900"),
            P(
                "Non-court appointments (meetings, deadlines, reminders).",
                cls="text-sm text-stone-500 mt-0.5 mb-5",
            ),
            AppointmentForm(),
        ),
        cls="p-6 app-card",
        id="appointment-form",
    )


def Nav(request):
    current_path = request.url.path

    def nav_link(text, href):
        is_active = current_path == href
        icon = NotStr(_NAV_ICONS.get(href, ""))
        return A(
            icon,
            Span(text, cls="truncate"),
            href=href,
            cls=(
                "flex items-center gap-2.5 w-full px-3 py-2 rounded-lg text-sm font-medium transition-colors "
                + ("nav-item-active" if is_active else "nav-item-idle")
            ),
        )

    return Nav_el(
        nav_link("Dashboard", "/dashboard"),
        nav_link("Add Case", "/case"),
        nav_link("Clients", "/client_details"),
        nav_link("Appointments", "/appointments"),
        cls="space-y-1 px-3 py-4",
    )


def Nav_el(*children, **kwargs):
    return Div(*children, role="navigation", **kwargs)


def layout(content, request):
    token = request.session.get("csrf_token", "")
    section = _PAGE_TITLES.get(request.url.path, "Diary")
    return (
        Title(f"{section} — 99Cases"),
        Div(
            Meta(name="csrf-token", content=token),
            # Desktop sidebar
            Aside(
                company_title(),
                Nav(request),
                cls="hidden md:flex md:flex-col w-56 shrink-0 app-sidebar min-h-screen border-r",
            ),
            # Mobile collapsible nav drawer
            Div(
                company_title(),
                Nav(request),
                id="mobile-nav-drawer",
                cls="hidden md:hidden app-sidebar border-b",
            ),
            # Main column
            Div(
                page_headers(request),
                Main(content, cls="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto"),
                cls="flex-1 flex flex-col min-w-0 min-h-screen app-canvas",
            ),
            cls="flex flex-col md:flex-row min-h-screen app-canvas",
        ),
    )
