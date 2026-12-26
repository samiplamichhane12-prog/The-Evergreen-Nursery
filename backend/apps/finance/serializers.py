from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import CashBankAccount, Expense, ExpenseCategory


class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = "__all__"


class CashBankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashBankAccount
        fields = "__all__"


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = "__all__"
        read_only_fields = ["status", "created_by"]

    def update(self, instance, validated_data):
        if instance.status != "draft":
            raise ValidationError({"detail": "Posted expenses cannot be modified."})
        return super().update(instance, validated_data)
