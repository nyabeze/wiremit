
from django.db import DatabaseError, connection, transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Customer, Transfer
from .serializers import (
    TransferCreateSerializer,
    TransferSerializer,
)
from .services import create_transfer


class HealthCheckView(APIView):

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

            return Response(
                {"status": "ok"},
                status=status.HTTP_200_OK
            )

        except DatabaseError:
            return Response(
                {"status": "error", "message": "Database unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class TransferCreateView(APIView):

    def post(self, request):
        serializer = TransferCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        transfer = create_transfer(serializer.validated_data)

        return Response(
            TransferSerializer(transfer).data,
            status=status.HTTP_201_CREATED
        )


class TransferDetailView(APIView):

    def get(self, request, pk):
        transfer = get_object_or_404(Transfer, pk=pk)

        return Response(
            TransferSerializer(transfer).data,
            status=status.HTTP_200_OK
        )


class TransferCancelView(APIView):

    def patch(self, request, pk):
        with transaction.atomic():
            transfer = get_object_or_404(
                Transfer.objects.select_for_update(),
                pk=pk
            )

            if transfer.status != Transfer.Status.PENDING:
                return Response(
                    {"error": "Only pending transfers can be cancelled."},
                    status=status.HTTP_409_CONFLICT
                )

            transfer.status = Transfer.Status.CANCELLED
            transfer.save(update_fields=["status"])

        return Response(
            TransferSerializer(transfer).data,
            status=status.HTTP_200_OK
        )


class CustomerTransfersView(APIView):

    def get(self, request, pk):
        customer = get_object_or_404(Customer, pk=pk)

        transfers = Transfer.objects.filter(
            customer=customer
        ).select_related(
            "customer", "recipient"
        ).order_by("-created_at")

        selected_status = request.query_params.get("status")

        if selected_status:
            valid_statuses = Transfer.Status.values

            if selected_status not in valid_statuses:
                return Response(
                    {"error": "Invalid transfer status."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            transfers = transfers.filter(status=selected_status)

        serializer = TransferSerializer(transfers, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

