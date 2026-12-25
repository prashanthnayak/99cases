import json
import sqlite3
from datetime import datetime

from fasthtml.common import *
from monsterui.all import *

from capsolver_ecourts import scrape_ecourts
from date_normalize import hearing_due_or_crossed, normalize_date_for_db, parse_strict_date
from components import (
    ClientDetails,
    MonsterForm,
    MonsterForm1,
    data_table,
    error_banner,
    layout,
    manual_refresh_form,
    success_banner,
)
from db_schema import (
    DB_PATH,
    case_exists_for_user,
    get_case_for_user,
    insertion,
    merge_case_history,
    update_case_hearing,
)
from logger import logger
from validation import (
    MAX_HISTORY_JSON_CHARS,
    validate_case_save,
    validate_cnr,
    validate_hearing_update,
    validate_history_list,
)


def _sort_case_history_rows_desc(rows: list[tuple]) -> list[tuple]:
    """Rows are (judge, hearing_date, purpose). Newest hearing first (chronological, not lexicographic)."""

    def _key(row: tuple) -> datetime:
        norm = normalize_date_for_db((row[1] or "").strip())
        if not norm:
            return datetime.min
        try:
            return datetime.strptime(norm[:10], "%d-%m-%Y")
        except ValueError:
            return datetime.min

    return sorted(rows, key=_key, reverse=True)


def db_case_lookup_fragment(cnr: str, user_id: int):
    conn = sqlite3.connect(DB_PATH)
    try:
        existing = conn.execute(
            "SELECT id, client_name, phone, registration_number, case_type, court_name FROM cases WHERE cnr_number=? AND user_id=?",
            (cnr, int(user_id)),
        ).fetchall()
        if not existing:
            return Div(error_banner("No case found for this CNR."), cls="space-y-4")

        case_ids = [r[0] for r in existing]
        if len(case_ids) == 1:
            hist_rows = conn.execute(
                "SELECT judge, hearing_date, purpose FROM case_history WHERE case_id=? OR (case_id IS NULL AND cnr_number=?)",
                (case_ids[0], cnr),
            ).fetchall()
        else:
            ph = ",".join("?" * len(case_ids))
            hist_rows = conn.execute(
                f"SELECT judge, hearing_date, purpose FROM case_history WHERE case_id IN ({ph}) OR (case_id IS NULL AND cnr_number=?)",
                tuple(case_ids) + (cnr,),
            ).fetchall()
        hist_rows = _sort_case_history_rows_desc(hist_rows)
    finally:
        conn.close()

    headers = ["Client", "Phone", "Reg No", "Case Type", "Court"]
    rows = [
        (
            Span(r[1] or "", cls="font-medium text-stone-900"),
            Span(r[2] or "", cls="tabular-nums whitespace-nowrap text-stone-600"),
            r[3] or "",
            r[4] or "",
            r[5] or "",
        )
        for r in existing
    ]
    history_headers = ["Court", "Hearing Date", "Purpose"]
    history_rows = [
        (
            r[0] or "",
            Span(r[1] or "", cls="tabular-nums whitespace-nowrap font-medium text-stone-800"),
            r[2] or "",
        )
        for r in hist_rows
    ]
    return Div(
        data_table(headers, rows, table_id="caseTable", title="Case Overview"),
        data_table(history_headers, history_rows, table_id="historyTable", title="Hearing History"),
        cls="space-y-6",
    )


def register(rt):
    @rt("/case")
    def case(request):
        return layout(
            Div(
                MonsterForm1(),
                Div(id="case-entry", cls="mt-6"),
                cls="space-y-4",
            ),
            request,
        )

    @rt("/client_details")
    def client_details(request, session):
        raw_cnr = (request.query_params.get("cnr") or "").strip()
        cnr = ""
        lookup_error = None
        if raw_cnr:
            cnr_clean, cerr = validate_cnr(raw_cnr)
            if cerr:
                lookup_error = cerr
            else:
                cnr = cnr_clean or ""
        if lookup_error:
            results_inner = Div(error_banner(lookup_error, dismiss=False), cls="space-y-4")
        elif cnr:
            results_inner = db_case_lookup_fragment(cnr, session["user_id"])
        else:
            results_inner = Div(
                P("Enter a CNR and click Fetch.", cls="text-stone-500 text-sm"),
                cls="app-card border-dashed p-8 text-center",
            )
        return layout(
            Div(
                ClientDetails(cnr_prefill=raw_cnr),
                Div(results_inner, id="case-results"),
                cls="space-y-6",
            ),
            request,
        )

    @rt("/dbfetchcase")
    async def post_dbfetchcase(cnr: str, session):
        cnr_clean, cerr = validate_cnr(cnr)
        if cerr:
            return Div(error_banner(cerr, dismiss=False), cls="space-y-4")
        return db_case_lookup_fragment(cnr_clean, session["user_id"])

    @rt("/fetchcase")
    async def post_fetchcase(cnr: str, session):
        uid = session["user_id"]
        cnr_clean, cerr = validate_cnr(cnr)
        if cerr:
            return error_banner(cerr, dismiss=False)
        logger.info("fetchcase start cnr=%s user_id=%s", cnr_clean, uid)
        if case_exists_for_user(uid, cnr_clean):
            logger.warning("fetchcase duplicate cnr=%s user_id=%s", cnr_clean, uid)
            return Div(
                Modal(
                    ModalTitle("Case already exists"),
                    ModalCloseButton("Close", cls=ButtonT.destructive, onclick="window.location='/case'"),
                    id="my-modal",
                ),
                Script("UIkit.modal('#my-modal').show();"),
            )

        case = await scrape_ecourts(cnr_clean)
        if not case:
            logger.error("fetchcase scrape failed cnr=%s user_id=%s", cnr_clean, uid)
            return error_banner("Failed to retrieve case details. Please try again.", dismiss=False)

        case["cnr"] = cnr_clean
        logger.info("fetchcase ok cnr=%s user_id=%s", cnr_clean, uid)
        return MonsterForm(case)

    @rt("/savecase", methods=["POST"])
    def save_case(
        session,
        case_title: str,
        client_name: str,
        phone: str,
        email: str,
        cnr: str,
        regno: str = "",
        court: str = "",
        filing: str = "",
        ctype: str = "",
        next_hearing_date: str = "",
        case_stage: str = "",
        sub_stage: str = "",
        history_list: str = "[]",
    ):
        uid = session["user_id"]
        if len(history_list) > MAX_HISTORY_JSON_CHARS:
            return error_banner("Case history data is too large.", dismiss=False)

        vd, verr = validate_case_save(
            case_title,
            client_name,
            phone,
            email,
            cnr,
            regno,
            court,
            filing,
            ctype,
            next_hearing_date,
            case_stage,
            sub_stage,
        )
        if verr:
            return error_banner(verr, dismiss=False)

        if case_exists_for_user(uid, vd["cnr"]):
            return error_banner("This case is already in your diary.", dismiss=False)

        try:
            parsed_history = json.loads(history_list or "[]")
        except json.JSONDecodeError:
            logger.exception("savecase invalid history_list JSON user_id=%s cnr=%s", uid, vd["cnr"])
            return error_banner("Could not save: invalid case history data.", dismiss=False)

        rows, herr = validate_history_list(parsed_history)
        if herr:
            return error_banner(herr, dismiss=False)

        try:
            insertion(
                uid,
                vd["cnr"],
                vd["case_title"],
                vd["client_name"],
                vd["phone"],
                vd["email"],
                vd["regno"],
                vd["ctype"],
                vd["court"],
                vd["filing"],
                vd["next_hearing_date"],
                vd["case_stage"],
                vd["sub_stage"],
                rows,
            )
        except sqlite3.IntegrityError:
            logger.warning("savecase duplicate cnr=%s user_id=%s", vd["cnr"], uid)
            return error_banner("This case is already in your diary.", dismiss=False)
        except Exception:
            logger.exception("savecase insertion failed user_id=%s cnr=%s", uid, vd["cnr"])
            return error_banner("Could not save to database. Please try again.", dismiss=False)

        return Div(
            success_banner("Case saved successfully!"),
            Script("setTimeout(function(){ window.location='/dashboard'; }, 1200);"),
        )

    @rt("/refresh_case", methods=["POST"])
    async def refresh_case(session, case_id: int):
        uid = session["user_id"]
        case = get_case_for_user(uid, case_id)
        if not case:
            return error_banner("Case not found.", dismiss=False)
        if not hearing_due_or_crossed(case.get("next_hearing_date")):
            return error_banner(
                "Refresh is only available on or after the next hearing date.",
                dismiss=False,
            )

        logger.info("refresh_case start case_id=%s user_id=%s", case_id, uid)
        scraped = await scrape_ecourts(case["cnr_number"])
        if not scraped:
            logger.error("refresh_case scrape failed case_id=%s user_id=%s", case_id, uid)
            return manual_refresh_form(
                case,
                "Could not refresh from eCourts. Enter the next hearing from the cause list or papers.",
            )

        scraped_hearing = scraped.get("next_hearing_date") or ""
        next_hearing = parse_strict_date(scraped_hearing) if scraped_hearing else None
        if scraped_hearing and not next_hearing:
            logger.warning("refresh_case unreadable hearing date case_id=%s user_id=%s", case_id, uid)
            return manual_refresh_form(
                case,
                "Refresh returned a hearing date that could not be read. Enter the next hearing from the cause list or papers.",
            )
        if not next_hearing:
            next_hearing = parse_strict_date(case.get("next_hearing_date"))
        if not next_hearing:
            return manual_refresh_form(
                case,
                "No readable next hearing date was returned. Enter the next hearing from the cause list or papers.",
            )
        case_stage = scraped.get("case_stage") or case.get("case_stage") or ""
        sub_stage = scraped.get("sub_stage") or case.get("sub_stage") or ""
        court_name = scraped.get("court_name")
        try:
            updated = update_case_hearing(
                uid,
                case_id,
                next_hearing,
                case_stage,
                sub_stage,
                court_name=court_name if court_name else None,
            )
        except ValueError:
            return manual_refresh_form(
                case,
                "Refresh returned a hearing date that could not be read. Enter the next hearing from the cause list or papers.",
            )
        if not updated:
            return error_banner("Could not update this case.", dismiss=False)
        merge_case_history(uid, case_id, case["cnr_number"], scraped.get("case_history") or [])
        logger.info("refresh_case ok case_id=%s user_id=%s", case_id, uid)
        return Div(
            success_banner("Case refreshed."),
            Script("setTimeout(function(){ window.location='/dashboard'; }, 800);"),
        )

    @rt("/manual_refresh_case", methods=["POST"])
    def manual_refresh_case(
        session,
        case_id: int,
        next_hearing_date: str,
        case_stage: str = "",
        sub_stage: str = "",
    ):
        uid = session["user_id"]
        case = get_case_for_user(uid, case_id)
        if not case:
            return error_banner("Case not found.", dismiss=False)
        vd, verr = validate_hearing_update(next_hearing_date, case_stage, sub_stage)
        if verr:
            return manual_refresh_form(case, verr)
        try:
            updated = update_case_hearing(
                uid,
                case_id,
                vd["next_hearing_date"],
                vd["case_stage"],
                vd["sub_stage"],
            )
        except ValueError as exc:
            return manual_refresh_form(case, str(exc))
        if not updated:
            return error_banner("Could not update this case.", dismiss=False)
        logger.info("manual_refresh_case ok case_id=%s user_id=%s", case_id, uid)
        return Div(
            success_banner("Case updated."),
            Script("setTimeout(function(){ window.location='/dashboard'; }, 800);"),
        )
