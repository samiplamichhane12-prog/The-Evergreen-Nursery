from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions_by_module import module_permission

from .models import Account, BankStatementLine, JournalEntry, TaxConfiguration
from .serializers import AccountSerializer, BankStatementLineSerializer, JournalEntrySerializer, TaxConfigurationSerializer
from .services import create_posted_entry, reverse_posted_entry


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [module_permission("accounting")]


class JournalEntryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JournalEntry.objects.prefetch_related("lines").all()
    serializer_class = JournalEntrySerializer
    permission_classes = [module_permission("accounting")]

    @action(detail=False, methods=["post"])
    def post_entry(self, request):
        data = request.data
        entry = create_posted_entry(
            number=data["number"],
            date=data["date"],
            description=data["description"],
            lines=data.get("lines", []),
            user=request.user,
            source_type=data.get("source_type", ""),
            source_id=data.get("source_id", ""),
        )
        return Response(JournalEntrySerializer(entry).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def reverse(self, request, pk=None):
        entry = self.get_object()
        reversal = reverse_posted_entry(entry=entry, user=request.user)
        return Response(JournalEntrySerializer(reversal).data)


class BankStatementLineViewSet(viewsets.ModelViewSet):
    queryset = BankStatementLine.objects.all()
    serializer_class = BankStatementLineSerializer
    permission_classes = [module_permission("accounting")]

    @action(detail=True, methods=["post"])
    def match(self, request, pk=None):
        line = self.get_object()
        entry = JournalEntry.objects.filter(id=request.data.get("journal_entry")).first()
        if not entry:
            return Response({"detail": "Journal entry not found."}, status=status.HTTP_400_BAD_REQUEST)
        line.matched_entry = entry
        line.is_matched = True
        line.save(update_fields=["matched_entry", "is_matched"])
        return Response(BankStatementLineSerializer(line).data)


class TaxConfigurationViewSet(viewsets.ModelViewSet):
    queryset = TaxConfiguration.objects.all()
    serializer_class = TaxConfigurationSerializer
    permission_classes = [module_permission("accounting")]
