import json

from fasthtml.common import *
from monsterui.all import *

from date_normalize import hearing_due_or_crossed, today_court_str

_lbl = "block text-sm font-medium text-slate-700 mb-1"
_inp = (
    "w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 "
    "placeholder-slate-400 shadow-sm focus:border-blue-600 focus:ring-2 focus:ring-blue-600/20 focus:outline-none"
)
_btn_primary = (
    "inline-flex items-center justify-center rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium "
    "text-white shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-600/40 "
    "transition-colors cursor-pointer"
)
_btn_secondary = (
    "inline-flex items-center justify-center rounded-lg border border-slate-300 bg-white px-4 py-2.5 "
    "text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 hover:text-slate-900 "
    "focus:outline-none focus:ring-2 focus:ring-slate-400/30 transition-colors cursor-pointer"
)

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
            H2("Add Case", cls="text-xl font-semibold text-slate-900 tracking-tight"),
            P(
                "Enter a 16-character eCourts CNR number to fetch case details.",
                cls="text-sm text-slate-500 mt-1",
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
        cls="bg-white rounded-xl border border-slate-200 p-6 shadow-sm",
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
            H2("Case Details", cls="text-lg font-semibold text-slate-900"),
            P("Review the fetched details and add client contact information before saving.", cls="text-sm text-slate-500 mt-0.5"),
            cls="mb-5 pb-4 border-b border-slate-100",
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
                cls="flex justify-end mt-6 pt-5 border-t border-slate-100",
            ),
            hx_post="/savecase",
            hx_target="#savecase-errors",
            hx_swap="innerHTML",
            hx_disabled_elt='button[type="submit"]',
        ),
        cls="space-y-4 p-6 bg-white rounded-xl border border-slate-200 shadow-sm",
        id="result",
    )


def refresh_button(case_id: int, next_hearing_date: str):
    due = hearing_due_or_crossed(next_hearing_date)
    cls = (
        "inline-flex items-center justify-center rounded-lg bg-amber-500 hover:bg-amber-600 "
        "text-white px-3 py-1.5 text-xs font-semibold shadow-sm transition-colors whitespace-nowrap cursor-pointer"
        if due
        else "inline-flex items-center justify-center rounded-lg bg-blue-600 hover:bg-blue-700 "
        "text-white px-3 py-1.5 text-xs font-semibold shadow-sm transition-colors whitespace-nowrap cursor-pointer"
    )
    title = (
        "Hearing date is today or already passed — refresh or update"
        if due
        else "Refresh this case from eCourts"
    )
    return Button(
        "Refresh",
        type="button",
        title=title,
        hx_post="/refresh_case",
        hx_vals=json.dumps({"case_id": int(case_id)}),
        hx_target="#refresh-panel",
        hx_swap="innerHTML",
        cls=cls,
    )


def manual_refresh_form(case: dict, message: str):
    return Div(
        error_banner(message, dismiss=False),
        P(
            f"Update {case.get('cnr_number') or 'this case'} from the cause list or papers.",
            cls="text-sm text-slate-600 mb-4",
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
                cls="flex justify-end mt-5 pt-4 border-t border-slate-100",
            ),
            hx_post="/manual_refresh_case",
            hx_target="#refresh-panel",
            hx_swap="innerHTML",
        ),
        cls="p-6 bg-white rounded-xl border border-slate-200 shadow-sm",
        id="manual-refresh-form",
    )


def ClientDetails(cnr_prefill: str = ""):
    return Div(
        Div(
            H2("Clients & Case History", cls="text-xl font-semibold text-slate-900 tracking-tight"),
            P(
                "Look up a saved case and its hearing history by CNR number.",
                cls="text-sm text-slate-500 mt-1",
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
        cls="bg-white rounded-xl border border-slate-200 p-6 shadow-sm",
    )


def page_headers(request):
    username = (request.session.get("username") or "User").strip()
    display_name = username[:1].upper() + username[1:] if username else "User"
    section = _PAGE_TITLES.get(request.url.path, "Diary")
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
                    cls="md:hidden inline-flex items-center justify-center rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 mr-3",
                ),
                Div(
                    P(section, cls="text-xs font-semibold uppercase tracking-wider text-blue-600"),
                    H2(
                        f"Diary of Advocate {display_name}",
                        cls="text-base sm:text-lg font-semibold text-slate-900 truncate",
                    ),
                    cls="min-w-0",
                ),
                cls="flex items-center min-w-0",
            ),
            Div(
                Span(
                    f"IST · {today_court_str()}",
                    cls="hidden sm:inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600 tabular-nums",
                ),
                Button(
                    "Logout",
                    type="button",
                    cls=(
                        "inline-flex items-center rounded-lg border border-slate-200 bg-white px-3.5 py-1.5 "
                        "text-sm font-medium text-slate-600 hover:border-red-200 hover:bg-red-50 "
                        "hover:text-red-700 transition-colors cursor-pointer"
                    ),
                    hx_post="/logout",
                    hx_swap="none",
                ),
                cls="flex items-center gap-3 shrink-0",
            ),
            cls="flex items-center justify-between gap-4",
        ),
        cls="bg-white border-b border-slate-200 px-4 sm:px-8 py-3.5 sticky top-0 z-20",
    )


def company_title():
    return Div(
        Div(
            Div(
                Img(src="/shri.png", alt="99Cases logo", cls="w-8 h-8 object-contain brand-logo-slate"),
                cls="w-10 h-10 rounded-xl bg-white/95 flex items-center justify-center shrink-0 shadow-sm",
            ),
            Div(
                H1("99Cases", cls="text-lg font-bold text-white tracking-tight leading-tight"),
                P("Legal Case Management", cls="text-xs text-slate-400 leading-tight mt-0.5"),
                cls="min-w-0",
            ),
            cls="flex items-center gap-3",
        ),
        cls="px-5 py-5 border-b border-slate-800",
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
        background:
            radial-gradient(circle at 20% 20%, rgba(37, 99, 235, 0.22), transparent 45%),
            radial-gradient(circle at 80% 80%, rgba(30, 64, 175, 0.2), transparent 45%),
            linear-gradient(160deg, #0f172a 0%, #1e293b 55%, #0f172a 100%);
    }
"""
        ),
        Div(
            Div(
                Div(
                    Div(
                        Img(src="/shri.png", alt="99Cases logo", cls="w-9 h-9 object-contain brand-logo-slate"),
                        cls="w-12 h-12 rounded-2xl bg-white/95 flex items-center justify-center mx-auto mb-4 shadow-md",
                    ),
                    H1("99Cases", cls="text-3xl font-bold text-white text-center tracking-tight"),
                    P("Legal Case Management", cls="text-slate-300 text-center mt-1.5 text-sm"),
                    cls="mb-7",
                ),
                Form(
                    Div(cls="min-h-0", id="error-msg"),
                    Div(
                        LabelInput(
                            "Username",
                            name="username",
                            id="username",
                            placeholder="Enter your username",
                            lbl_cls=_lbl,
                            input_cls=_inp,
                        ),
                        LabelInput(
                            "Password",
                            name="password",
                            id="password",
                            type="password",
                            placeholder="Enter your password",
                            lbl_cls=_lbl,
                            input_cls=_inp,
                        ),
                        cls="space-y-4",
                    ),
                    Button(
                        "Login",
                        type="submit",
                        cls=f"{_btn_primary} w-full mt-6 py-2.5",
                    ),
                    cls="bg-white p-8 rounded-2xl shadow-xl border border-slate-200/80",
                    hx_post="/login",
                    hx_target="#error-msg",
                    hx_headers=json.dumps({"X-CSRF-Token": csrf_token}),
                ),
                cls="w-full max-w-sm px-4",
            ),
            cls="min-h-screen flex items-center justify-center py-12",
        ),
        cls="login-backdrop min-h-screen",
    ),
    )


def ex_card3(total_cases: int, hearings_today: int, appointments_today: int):
    def dash_card(name, value, accent_cls="text-slate-900", badge_cls="bg-slate-100 text-slate-600", badge_text=""):
        return Div(
            Div(
                P(name, cls="text-xs font-semibold uppercase tracking-wider text-slate-500"),
                Span(badge_text, cls=f"inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium {badge_cls}")
                if badge_text
                else None,
                cls="flex items-center justify-between gap-2",
            ),
            P(str(value), cls=f"text-3xl font-bold tracking-tight tabular-nums mt-2 {accent_cls}"),
            cls="bg-white rounded-xl border border-slate-200 px-5 py-4 shadow-sm",
        )

    hearing_accent = "text-blue-700" if hearings_today > 0 else "text-slate-900"
    hearing_badge_cls = "bg-amber-50 text-amber-700 border border-amber-200" if hearings_today > 0 else "bg-slate-100 text-slate-500"
    hearing_badge_txt = "Due today" if hearings_today > 0 else "Clear"

    team = [
        dash_card("Total Cases", total_cases),
        dash_card("Hearings Today", hearings_today, accent_cls=hearing_accent, badge_cls=hearing_badge_cls, badge_text=hearing_badge_txt),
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
            H3(title, cls="text-base font-semibold text-slate-900"),
            P(subtitle, cls="text-xs text-slate-500 mt-0.5") if subtitle else None,
            cls="px-6 pt-5 pb-3 border-b border-slate-100",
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
        cls="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden",
    )


def _flash_dismiss_attrs():
    return dict(
        hx_get="/hx_empty",
        hx_trigger="revealed delay:5s once",
        hx_swap="outerHTML",
    )


def error_banner(msg: str, *, dismiss: bool = True):
    cls = "rounded-lg border border-red-200 bg-red-50 px-4 py-3 mb-4"
    extra = _flash_dismiss_attrs() if dismiss else {}
    return Div(P(msg, cls="text-red-700 text-sm font-medium"), cls=cls, **extra)


def success_banner(msg: str, *, dismiss: bool = True):
    cls = "rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 mb-4"
    extra = _flash_dismiss_attrs() if dismiss else {}
    return Div(P(msg, cls="text-emerald-800 text-sm font-medium"), cls=cls, **extra)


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
            cls="flex flex-wrap justify-end gap-3 mt-6 pt-5 border-t border-slate-100",
        ),
        cls="space-y-1",
        hx_post="/save_appointment",
        hx_target="#appointments-panel",
        hx_swap="outerHTML",
    )


def appointment_form_card():
    return Div(
        Div(
            H3("New appointment", cls="text-lg font-semibold text-slate-900"),
            P(
                "Non-court appointments (meetings, deadlines, reminders).",
                cls="text-sm text-slate-500 mt-0.5 mb-5",
            ),
            AppointmentForm(),
        ),
        cls="p-6 bg-white rounded-xl shadow-sm border border-slate-200",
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
                "flex items-center gap-3 w-full px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors "
                + (
                    "bg-blue-600 text-white shadow-sm"
                    if is_active
                    else "text-slate-300 hover:bg-slate-800 hover:text-white"
                )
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
                cls="hidden md:flex md:flex-col w-56 shrink-0 bg-slate-900 min-h-screen border-r border-slate-800",
            ),
            # Mobile collapsible nav drawer
            Div(
                company_title(),
                Nav(request),
                id="mobile-nav-drawer",
                cls="hidden md:hidden bg-slate-900 border-b border-slate-800",
            ),
            # Main column
            Div(
                page_headers(request),
                Main(content, cls="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto"),
                cls="flex-1 flex flex-col min-w-0 min-h-screen bg-slate-50",
            ),
            cls="flex flex-col md:flex-row min-h-screen bg-slate-50",
        ),
    )
