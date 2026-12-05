from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ProductImageViewSet, ProductViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")
router.register(
    r"products/(?P<product_slug>[\w-]+)/images",
    ProductImageViewSet,
    basename="product-image",
)

urlpatterns = router.urls
