from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import JournalEntry, JournalLine


@transaction.atomic
def create_posted_entry(*, number, date, description, lines, user, source_type="", source_id="", event_key=""):
    if not event_key and source_type and source_id:
        event_key = f"{source_type}:{source_id}"
    if event_key and JournalEntry.objects.filter(event_key=event_key).exists():
        raise ValidationError({"detail": "This accounting event has already been posted."})
    parsed_lines = []
    debit_total = Decimal("0")
    credit_total = Decimal("0")

    if not lines:
        raise ValidationError({"lines": "At least one journal line is required."})

    for line in lines:
        debit = Decimal(str(line.get("debit", "0")))
        credit = Decimal(str(line.get("credit", "0")))
        if debit < 0 or credit < 0:
            raise ValidationError({"lines": "Debit and credit amounts cannot be negative."})
        if (debit > 0) == (credit > 0):
            raise ValidationError({"lines": "Each journal line must have either debit or credit, but not both."})
        debit_total += debit
        credit_total += credit
        parsed_lines.append((line["account"], line.get("description", ""), debit, credit))

    if debit_total != credit_total:
        raise ValidationError({"lines": "Debits and credits must balance."})

    entry = JournalEntry.objects.create(
        number=number,
        date=date,
        description=description,
        status=JournalEntry.Status.POSTED,
        source_type=source_type,
        source_id=str(source_id),
        event_key=event_key,
        created_by=user,
        posted_at=timezone.now(),
    )
    JournalLine.objects.bulk_create([
        JournalLine(
            entry=entry,
            account_id=account_id,
            description=line_description,
            debit=debit,
            credit=credit,
        )
        for account_id, line_description, debit, credit in parsed_lines
    ])
    return entry


@transaction.atomic
def reverse_posted_entry(*, entry, user):
    if entry.status != JournalEntry.Status.POSTED:
        raise ValidationError({"detail": "Only posted entries can be reversed."})
    if entry.reversals.filter(status=JournalEntry.Status.POSTED).exists():
        raise ValidationError({"detail": "This entry has already been reversed."})

    lines = [
        {
            "account": line.account_id,
            "description": f"Reversal of {entry.number}",
            "debit": line.credit,
            "credit": line.debit,
        }
        for line in entry.lines.all()
    ]
    reversal = create_posted_entry(
        number=f"{entry.number}-REV",
        date=timezone.localdate(),
        description=f"Reversal of {entry.number}",
        lines=lines,
        user=user,
        source_type="JournalEntry",
        source_id=entry.id,
    )
    entry.status = JournalEntry.Status.REVERSED
    entry.save(update_fields=["status"])
    reversal.reversed_entry = entry
    reversal.save(update_fields=["reversed_entry"])
    return reversal
