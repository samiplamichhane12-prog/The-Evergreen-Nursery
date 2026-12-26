from rest_framework import viewsets
from apps.accounts.permissions_by_module import module_permission

from .models import AttributeDefinition, AttributeOption, CategoryAttribute
from .serializers import AttributeDefinitionSerializer, AttributeOptionSerializer, CategoryAttributeSerializer


class AttributeDefinitionViewSet(viewsets.ModelViewSet):
    queryset = AttributeDefinition.objects.prefetch_related("options").all()
    serializer_class = AttributeDefinitionSerializer
    permission_classes = [module_permission("catalogue")]


class AttributeOptionViewSet(viewsets.ModelViewSet):
    queryset = AttributeOption.objects.all()
    serializer_class = AttributeOptionSerializer
    permission_classes = [module_permission("catalogue")]


class CategoryAttributeViewSet(viewsets.ModelViewSet):
    queryset = CategoryAttribute.objects.select_related("category", "attribute").all()
    serializer_class = CategoryAttributeSerializer
    permission_classes = [module_permission("catalogue")]
