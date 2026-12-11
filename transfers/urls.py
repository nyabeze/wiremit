
from django.urls import path

from .views import (
    HealthCheckView,
    TransferCreateView,
    TransferDetailView,
    TransferCancelView,
    CustomerTransfersView,
)

urlpatterns = [
    path("health", HealthCheckView.as_view(), name="health"),

    path("transfers", TransferCreateView.as_view(), name="create-transfer"),

    path("transfers/<int:pk>", TransferDetailView.as_view(), name="transfer-detail"),

    path("transfers/<int:pk>/cancel", TransferCancelView.as_view(), name="cancel-transfer"),

    path(
        "customers/<int:pk>/transfers",
        CustomerTransfersView.as_view(),
        name="customer-transfers"
    ),
]
