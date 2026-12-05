from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import permissions, viewsets
from rest_framework.parsers import FormParser, MultiPartParser

from apps.common.permissions import IsAdminOrReadOnly

from .filters import ProductFilter
from .models import Category, Product, ProductImage
from .serializers import (
    CategorySerializer,
    ProductDetailSerializer,
    ProductImageSerializer,
    ProductListSerializer,
)


@extend_schema_view(list=extend_schema(tags=["Categories"]), retrieve=extend_schema(tags=["Categories"]))
class CategoryViewSet(viewsets.ModelViewSet):
    """Public read access; create/update/delete restricted to admins."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    search_fields = ["name", "description"]
    ordering_fields = ["name", "created_at"]


@extend_schema_view(list=extend_schema(tags=["Products"]), retrieve=extend_schema(tags=["Products"]))
class ProductViewSet(viewsets.ModelViewSet):
    """
    Public: search, filter, paginate, view detail.
    Admin only: create, update, delete.
    """

    queryset = Product.objects.select_related("category").prefetch_related("images")
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"
    filterset_class = ProductFilter
    search_fields = ["name", "description", "category__name"]
    ordering_fields = ["price", "created_at", "name"]

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_authenticated and (
            self.request.user.is_staff or getattr(self.request.user, "role", None) == "admin"
        )):
            qs = qs.filter(is_active=True)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return ProductListSerializer
        return ProductDetailSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@extend_schema(tags=["Products"])
class ProductImageViewSet(viewsets.ModelViewSet):
    """Admin-only: attach/remove images for a product."""

    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        qs = super().get_queryset()
        product_slug = self.kwargs.get("product_slug")
        if product_slug:
            qs = qs.filter(product__slug=product_slug)
        return qs

    def perform_create(self, serializer):
        product = Product.objects.get(slug=self.kwargs["product_slug"])
        serializer.save(product=product)
