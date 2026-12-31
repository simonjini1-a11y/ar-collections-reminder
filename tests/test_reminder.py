from datetime import date
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sap_client import MockErpClient, Invoice
from mailer import MockMailer
from logger import RunLogger
from reminder import run_reminder_cycle


def make_setup(invoices, pdf_index=None):
    return MockErpClient(invoices), MockMailer(), RunLogger(), (pdf_index or {})


def test_sends_reminder_for_overdue_invoice_with_pdf():
    inv = Invoice("1", "Cust", "a@example.com", date(2026, 1, 1), 100.0)
    erp, mailer, logger, pdfs = make_setup([inv], {"INV_1.pdf": True})

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["sent"] == 1
    assert mailer.sent[0]["to"] == "a@example.com"
    assert mailer.sent[0]["attachment"] == "INV_1.pdf"


def test_skips_paid_invoices():
    inv = Invoice("1", "Cust", "a@example.com", date(2026, 1, 1), 100.0, paid=True)
    erp, mailer, logger, pdfs = make_setup([inv], {"INV_1.pdf": True})

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["sent"] == 0
    assert mailer.sent == []


def test_skips_invoices_not_yet_due():
    inv = Invoice("1", "Cust", "a@example.com", date(2026, 3, 1), 100.0)
    erp, mailer, logger, pdfs = make_setup([inv], {"INV_1.pdf": True})

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["sent"] == 0


def test_skips_and_logs_when_no_email_on_file():
    inv = Invoice("1", "Cust", "", date(2026, 1, 1), 100.0)
    erp, mailer, logger, pdfs = make_setup([inv], {"INV_1.pdf": True})

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["skipped_no_email"] == 1
    assert any(e["reason"] == "no email on file" for e in logger.events)


def test_skips_and_logs_when_pdf_missing():
    inv = Invoice("1", "Cust", "a@example.com", date(2026, 1, 1), 100.0)
    erp, mailer, logger, pdfs = make_setup([inv], {})

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["skipped_no_pdf"] == 1


def test_picks_most_recent_pdf_when_multiple_match():
    inv = Invoice("40003", "Cust", "a@example.com", date(2026, 1, 1), 100.0)
    pdf_index = {"INV_40003_v1.pdf": True, "INV_40003_v2.pdf": True}
    erp, mailer, logger, pdfs = make_setup([inv], pdf_index)

    run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert mailer.sent[0]["attachment"] == "INV_40003_v2.pdf"


def test_does_not_match_pdf_by_digit_substring_of_another_invoice():
    # Invoice "0001" must not be matched to the PDF for the unrelated
    # invoice "40001" just because "0001" happens to appear inside it.
    inv = Invoice("0001", "Cust", "a@example.com", date(2026, 1, 1), 100.0)
    pdf_index = {"INV_40001_AcmeLabs.pdf": True}
    erp, mailer, logger, pdfs = make_setup([inv], pdf_index)

    results = run_reminder_cycle(erp, mailer, pdfs, logger, as_of=date(2026, 2, 1))

    assert results["skipped_no_pdf"] == 1
    assert mailer.sent == []
