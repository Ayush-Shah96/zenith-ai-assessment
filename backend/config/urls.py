from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.products.views import ProductViewSet
from apps.customers.views import CustomerViewSet
from apps.pricing.views import PriceViewSet
from apps.inventory.views import InventoryViewSet
from apps.sales.views import SalesActivityViewSet
from apps.quotes.views import QuoteViewSet

router = DefaultRouter()
router.register("products", ProductViewSet, basename="products")
router.register("customers", CustomerViewSet, basename="customers")
router.register("prices", PriceViewSet, basename="prices")
router.register("inventory", InventoryViewSet, basename="inventory")
router.register("sales-activities", SalesActivityViewSet, basename="sales-activities")
router.register("quotes", QuoteViewSet, basename="quotes")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/employees/", include("apps.accounts.employee_urls")),
    path("api/dashboard/", include("apps.core.urls")),
    path("api/ai/", include("apps.ai.urls")),
    path("api/", include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.customers.views import CustomerViewSet
from apps.inventory.views import InventoryViewSet
from apps.pricing.views import PriceViewSet
from apps.products.views import ProductViewSet
from apps.quotes.views import QuoteViewSet
from apps.sales.views import SalesActivityViewSet


router = DefaultRouter()

router.register(
    "products",
    ProductViewSet,
    basename="products",
)

router.register(
    "customers",
    CustomerViewSet,
    basename="customers",
)

router.register(
    "prices",
    PriceViewSet,
    basename="prices",
)

router.register(
    "inventory",
    InventoryViewSet,
    basename="inventory",
)

router.register(
    "sales-activities",
    SalesActivityViewSet,
    basename="sales-activities",
)

router.register(
    "quotes",
    QuoteViewSet,
    basename="quotes",
)


urlpatterns = [
    path(
        "admin/",
        admin.site.urls,
    ),

    path(
        "api/auth/",
        include("apps.accounts.urls"),
    ),

    path(
        "api/employees/",
        include("apps.accounts.employee_urls"),
    ),

    path(
        "api/dashboard/",
        include("apps.core.urls"),
    ),

    path(
        "api/ai/",
        include("apps.ai.urls"),
    ),

    path(
        "api/knowledge/",
        include("apps.knowledge.urls"),
    ),

    path(
        "api/",
        include(router.urls),
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )