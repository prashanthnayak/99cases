import sqlite3

from date_normalize import hearing_due_or_crossed, normalize_date_for_db, parse_strict_date
from db_schema import DB_PATH, create_user, insertion
from validation import (
    validate_appointment,
    validate_case_save,
    validate_cnr,
    validate_email_required,
    validate_history_list,
    validate_login,
    validate_phone_required,
)


def test_cnr_requires_16_safe_chars():
    assert validate_cnr("ABC123")[0] is None
    assert validate_cnr("KAUP050003552024")[0] == "KAUP050003552024"
    assert validate_cnr("KAUP05000355202!")[0] is None


def test_phone_must_be_10_digits():
    assert validate_phone_required("9876543210")[0] == "9876543210"
    assert validate_phone_required("98765abcde")[0] is None
    assert validate_phone_required("12345")[0] is None


def test_email_accepts_ordinary_length_and_rejects_junk():
    ok, err = validate_email_required("advocate.office@example.com")
    assert err is None
    assert ok == "advocate.office@example.com"
    assert validate_email_required("not-an-email")[0] is None
    assert validate_email_required("a@b")[0] is None


def test_password_allows_more_than_30_chars():
    creds, err = validate_login("qaadvocate", "a" * 40)
    assert err is None
    assert creds[1] == "a" * 40
    assert validate_login("qaadvocate", "a" * 129)[0] is None


def test_case_and_appointment_dates_must_be_real():
    case, err = validate_case_save(
        "Title",
        "Client",
        "9876543210",
        "client@example.com",
        "KAUP050003552024",
        "",
        "Court",
        "",
        "",
        "notadate",
        "",
        "",
    )
    assert case is None
    assert "real date" in err

    appt, aerr = validate_appointment("Meet", "notadate", "Office", "")
    assert appt is None
    assert "real date" in aerr

    good, gerr = validate_appointment("Meet", "2026-12-25", "Office", "")
    assert gerr is None
    assert good["event_date"] == "25-12-2026"


def test_history_dates_must_be_real():
    rows, err = validate_history_list(
        [{"judge": "Judge", "hearing_date": "notadate", "purpose": "Evidence"}]
    )
    assert rows is None
    assert "hearing date" in err

    rows, err = validate_history_list(
        [{"judge": "Judge", "hearing_date": "10th November 2025", "business_date": "09-11-2025"}]
    )
    assert err is None
    assert rows[0]["hearing_date"] == "10-11-2025"


def test_unreadable_dates_are_not_stored_raw():
    assert parse_strict_date("notadate") is None
    assert normalize_date_for_db("notadate") is None
    assert hearing_due_or_crossed("notadate") is True
    assert hearing_due_or_crossed("01-01-2099") is False


def test_refresh_button_disabled_before_hearing_and_enabled_on_or_after():
    from fasthtml.common import to_xml
    from components import refresh_button

    future_html = to_xml(refresh_button(1, "01-01-2099"))
    assert "disabled" in future_html
    assert "refresh-btn-disabled" in future_html
    assert "hx-post" not in future_html

    due_html = to_xml(refresh_button(1, "01-01-2020"))
    assert "refresh-btn-enabled" in due_html
    assert "hx-post=\"/refresh_case\"" in due_html
    assert "disabled" not in due_html


def test_duplicate_cnr_blocked_by_unique_index():
    uid = create_user("dupuser", "dup@example.com", "QaPass123!")
    insertion(
        uid,
        "KAUP050003552024",
        "Title",
        "Client",
        "9876543210",
        "client@example.com",
        "",
        "",
        "Court",
        "",
        "25-12-2026",
        "",
        "",
        [],
    )
    try:
        insertion(
            uid,
            "KAUP050003552024",
            "Title 2",
            "Client",
            "9876543210",
            "client@example.com",
            "",
            "",
            "Court",
            "",
            "26-12-2026",
            "",
            "",
            [],
        )
        raised = False
    except sqlite3.IntegrityError:
        raised = True
    assert raised

    conn = sqlite3.connect(DB_PATH)
    try:
        indexes = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_cases_user_cnr'"
            )
        ]
    finally:
        conn.close()
    assert indexes == ["idx_cases_user_cnr"]
