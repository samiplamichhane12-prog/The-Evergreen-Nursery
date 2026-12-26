from rest_framework import permissions, viewsets

from .models import AttributeDefinition, AttributeOption, CategoryAttribute
from .serializers import AttributeDefinitionSerializer, AttributeOptionSerializer, CategoryAttributeSerializer


class AttributeDefinitionViewSet(viewsets.ModelViewSet):
    queryset = AttributeDefinition.objects.prefetch_related("options").all()
    serializer_class = AttributeDefinitionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AttributeOptionViewSet(viewsets.ModelViewSet):
    queryset = AttributeOption.objects.all()
    serializer_class = AttributeOptionSerializer
    permission_classes = [permissions.IsAuthenticated]


class CategoryAttributeViewSet(viewsets.ModelViewSet):
    queryset = CategoryAttribute.objects.select_related("category", "attribute").all()
    serializer_class = CategoryAttributeSerializer
    permission_classes = [permissions.IsAuthenticated]
