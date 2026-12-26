from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import CashBankAccount, Expense, ExpenseCategory
from .serializers import CashBankAccountSerializer, ExpenseCategorySerializer, ExpenseSerializer
from .services import post_expense


class ExpenseCategoryViewSet(viewsets.ModelViewSet):
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class CashBankAccountViewSet(viewsets.ModelViewSet):
    queryset = CashBankAccount.objects.all()
    serializer_class = CashBankAccountSerializer
    permission_classes = [permissions.IsAuthenticated]


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        post_expense(self.get_object())
        return Response(ExpenseSerializer(self.get_object()).data)
