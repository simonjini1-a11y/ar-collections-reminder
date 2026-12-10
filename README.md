# AR Collections Reminder (sample)

Automated accounts-receivable reminders that go out on time, every time, instead of depending on someone remembering to check a report.

## Overview

A small, self-contained example of a pattern I use in production: making sure payment reminders actually go out, on time, every time, instead of depending on someone remembering to check a report. In production, this pattern meaningfully improved on-time collections — not because the reminders got friendlier, but because they stopped depending on a person remembering to send them.

This repo is a clean-room recreation of the architecture behind a production system I built and operate (integrated with SAP Business One and Outlook). The code here uses fictional customers and a mocked ERP/mail client — no company, customer, or employee data of any kind.

## Architecture

![Architecture diagram](architecture.png)

overdue invoices (SAP: unpaid + past due date) -> `sap_client.py` matches each to its most recent invoice PDF on the shared file store -> `reminder.py` orchestrates the run -> `mailer.py` sends the reminder with the PDF attached (Outlook in production, via COM automation against the already-running instance) -> `logger.py` records every send and every skip, with a reason

## Key features (what's production-grade here)

- Every skip has a reason and is logged (no email on file, no matching PDF, already paid) — nothing silently drops
- Picks the most recent PDF when an invoice has been reprinted more than once
- Idempotent against already-paid invoices
- Self-tests cover the overdue/paid/no-email/no-pdf/multiple-PDF-versions cases (`tests/test_reminder.py`)

## Tech stack

Python 3, standard library only (no external runtime dependencies). `pytest` for tests. Mocked ERP (SAP) and mail (Outlook) clients in place of the real integrations used in production.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q
python demo.py
```

## What this is not

This is not the production code. It contains no real business logic specific to any employer, no customer data, and no credentials. It exists to show the pattern, for anyone evaluating how I think about building automation that has to run unattended and be trusted.

## License

All rights reserved — see [LICENSE](LICENSE). This is a public portfolio demo; viewing is welcome, but reuse requires permission.
