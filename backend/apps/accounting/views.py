from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Account, JournalEntry
from .serializers import AccountSerializer, JournalEntrySerializer
from .services import create_posted_entry, reverse_posted_entry


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [permissions.IsAuthenticated]


class JournalEntryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JournalEntry.objects.prefetch_related("lines").all()
    serializer_class = JournalEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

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
