import sqlite3

from fasthtml.common import *

from components import data_table, ex_card3, layout, refresh_button
from date_normalize import today_court_str
from db_schema import DB_PATH
from urllib.parse import quote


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
                c[1],
                c[2],
                A(
                    c[3],
                    href=f"/client_details?cnr={quote(c[3], safe='')}",
                    cls="text-blue-600 underline hover:text-blue-800 font-medium",
                ),
                c[4],
                c[5],
                c[6],
                c[7],
                c[8],
                refresh_button(c[0], c[7] or ""),
            )
            for c in my_cases
        ]

        return layout(
            Div(
                ex_card3(total_cases, hearings_today, appointments_today),
                P(
                    "Refresh is blue while the next hearing is still ahead. It turns amber when that date is today or already passed.",
                    cls="text-sm text-gray-600 mt-6",
                ),
                Div(id="refresh-panel", cls="mt-4"),
                data_table(headers, rows, table_id="maintable"),
            ),
            request,
        )
