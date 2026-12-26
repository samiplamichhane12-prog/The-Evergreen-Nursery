from rest_framework import serializers

from .models import Account, BankStatementLine, JournalEntry, JournalLine, TaxConfiguration


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ["id", "code", "name", "account_type", "parent", "is_posting", "is_active", "description"]


class JournalLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalLine
        fields = ["id", "account", "description", "debit", "credit"]


class JournalEntrySerializer(serializers.ModelSerializer):
    lines = JournalLineSerializer(many=True, read_only=True)

    class Meta:
        model = JournalEntry
        fields = [
            "id", "number", "date", "description", "status", "source_type", "source_id",
            "created_by", "reversed_entry", "created_at", "posted_at", "lines",
        ]
        read_only_fields = ["status", "created_by", "reversed_entry", "created_at", "posted_at"]


class BankStatementLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankStatementLine
        fields = "__all__"


class TaxConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxConfiguration
        fields = "__all__"
