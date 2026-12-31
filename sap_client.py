"""
Mocked ERP/SAP-style client for overdue invoices.

In production this talks to SAP Business One's DI API (SAPbobsCOM) over the
local network. Here it's an in-memory stand-in with the same shape, so the
rest of the pipeline can be exercised and tested without a live ERP.
"""

import re
from dataclasses import dataclass
from datetime import date


@dataclass
class Invoice:
    doc_num: str
    customer_name: str
    customer_email: str
    due_date: date
    total: float
    paid: bool = False


class MockErpClient:
    """Stands in for the DI API connection + query used in production."""

    def __init__(self, invoices=None):
        self._invoices = invoices or []

    def get_overdue_invoices(self, as_of: date):
        """Return unpaid invoices whose due date has passed."""
        return [
            inv for inv in self._invoices
            if not inv.paid and inv.due_date < as_of
        ]

    def find_invoice_pdf(self, doc_num: str, pdf_index: dict):
        """
        Production matches each overdue invoice to its already-generated PDF
        on a shared drive by invoice number embedded in the filename, picking
        the most recent file if more than one exists (reprints happen).

        The invoice number must appear as a whole token (bounded by the
        start/end of the name or a non-digit character) — a plain substring
        check would let invoice "0001" match a PDF for an unrelated invoice
        "40001" just because "0001" happens to appear inside it.
        """
        pattern = re.compile(r"(?<!\d)" + re.escape(doc_num) + r"(?!\d)")
        candidates = sorted(
            (name for name in pdf_index if pattern.search(name)),
            reverse=True,
        )
        return candidates[0] if candidates else None
