from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import AdditionalLabour, Employee, WagePayment
from .serializers import AdditionalLabourSerializer, EmployeeSerializer, WagePaymentSerializer
from .services import post_wage_payment


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAuthenticated]


class WagePaymentViewSet(viewsets.ModelViewSet):
    queryset = WagePayment.objects.all()
    serializer_class = WagePaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def post(self, request, pk=None):
        post_wage_payment(self.get_object())
        return Response(WagePaymentSerializer(self.get_object()).data)


class AdditionalLabourViewSet(viewsets.ModelViewSet):
    queryset = AdditionalLabour.objects.all()
    serializer_class = AdditionalLabourSerializer
    permission_classes = [permissions.IsAuthenticated]
