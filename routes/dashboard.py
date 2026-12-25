import sqlite3
from urllib.parse import quote

from fasthtml.common import *

from components import data_table, ex_card3, layout, refresh_button
from date_normalize import today_court_str
from db_schema import DB_PATH


def register(rt):
    @rt("/dashboard")
    def dashboard(request, session):
        headers = [
            "Client",
            "Phone",
            "CNR",
            "Reg No",
            "Case Type",
            "Court",
            "Next Hearing",
            "Sub Stage",
            "Refresh",
        ]
        uid = session["user_id"]
        today = today_court_str()

        conn = sqlite3.connect(DB_PATH)
        try:
            my_cases = conn.execute(
                """
                SELECT id, client_name, phone, cnr_number, registration_number, case_type,
                       court_name, next_hearing_date, sub_stage
                FROM cases WHERE user_id=?
                """,
                (uid,),
            ).fetchall()
            appointments_today = conn.execute(
                "SELECT COUNT(*) FROM events WHERE user_id=? AND event_date=? AND case_id IS NULL",
                (uid, today),
            ).fetchone()[0]
        finally:
            conn.close()

        total_cases = len(my_cases)
        hearings_today = sum(1 for c in my_cases if (c[7] or "").strip() == today)

        rows = [
            (
                Span(c[1] or "", cls="font-medium text-slate-900 whitespace-nowrap"),
                Span(c[2] or "", cls="tabular-nums whitespace-nowrap text-slate-600"),
                A(
                    c[3],
                    href=f"/client_details?cnr={quote(c[3], safe='')}",
                    cls="font-mono-code text-blue-700 hover:text-blue-900 hover:underline font-medium whitespace-nowrap",
                ),
                c[4] or "",
                c[5] or "",
                c[6] or "",
                Span(c[7] or "", cls="tabular-nums whitespace-nowrap font-medium text-slate-800"),
                c[8] or "",
                refresh_button(c[0], c[7] or ""),
            )
            for c in my_cases
        ]

        return layout(
            Div(
                ex_card3(total_cases, hearings_today, appointments_today),
                Div(id="refresh-panel", cls="empty:hidden"),
                data_table(
                    headers,
                    rows,
                    table_id="maintable",
                    title="Cases",
                    subtitle="Refresh is blue while the next hearing is ahead, and amber when today or already passed.",
                    non_sortable_last=True,
                ),
                cls="space-y-6",
            ),
            request,
        )
