from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from .models import CashBankAccount, Expense, ExpenseCategory
from .serializers import CashBankAccountSerializer, ExpenseCategorySerializer, ExpenseSerializer
from .services import post_expense


class ExpenseCategoryViewSet(viewsets.ModelViewSet):
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    permission_classes = [module_permission("finance")]


class CashBankAccountViewSet(viewsets.ModelViewSet):
    queryset = CashBankAccount.objects.all()
    serializer_class = CashBankAccountSerializer
    permission_classes = [module_permission("finance")]


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [module_permission("finance")]

    def destroy(self, request, *args, **kwargs):
        expense = self.get_object()
        if expense.status != Expense.Status.DRAFT:
            return Response({"detail": "Posted expenses cannot be deleted."}, status=400)
        return super().destroy(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        post_expense(self.get_object())
        return Response(ExpenseSerializer(self.get_object()).data)
