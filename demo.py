from datetime import date
from sap_client import MockErpClient, Invoice
from mailer import MockMailer
from logger import RunLogger
from reminder import run_reminder_cycle

invoices = [
    Invoice("40001", "Acme Labs", "ap@acmelabs.example", date(2026, 11, 1), 1285.00),
    Invoice("40002", "Northwind Scientific", "", date(2026, 11, 3), 640.00),  # no email on file
    Invoice("40003", "Blue River Diagnostics", "billing@blueriver.example", date(2026, 11, 10), 220.00),
    Invoice("40004", "Acme Labs", "ap@acmelabs.example", date(2026, 10, 2), 1462.00, paid=True),  # already paid
]

pdf_index = {
    "INV_40001_AcmeLabs.pdf": True,
    "INV_40003_BlueRiver_v2.pdf": True,
    "INV_40003_BlueRiver_v1.pdf": True,  # older reprint; v2 should win
}

erp = MockErpClient(invoices)
mailer = MockMailer()
logger = RunLogger()

results = run_reminder_cycle(erp, mailer, pdf_index, logger, as_of=date(2026, 12, 1))

print("Run results:", results)
print()
for m in mailer.sent:
    print(f"-> {m['to']}  [{m['subject']}]  attachment={m['attachment']}")
print()
print(f"{len(logger.events)} events logged "
      f"({sum(1 for e in logger.events if e['type'] == 'skipped')} skipped, "
      f"with reasons preserved for audit).")
