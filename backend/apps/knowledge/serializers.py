from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.SerializerMethodField()
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "category",
            "product",
            "product_name",
            "version",
            "effective_date",
            "expiration_date",
            "status",
            "file",
            "uploaded_by",
            "uploaded_by_name",
            "uploaded_at",
            "published_at",
            "mime_type",
            "file_size",
            "extracted_text",
            "processing_error",
            "indexed_at",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "uploaded_by",
            "uploaded_by_name",
            "uploaded_at",
            "published_at",
            "mime_type",
            "file_size",
            "extracted_text",
            "processing_error",
            "indexed_at",
            "created_at",
            "updated_at",
        ]

    def get_uploaded_by_name(self, obj):
        employee = getattr(
            obj.uploaded_by,
            "employee_profile",
            None,
        )

        if employee:
            return employee.full_name

        return obj.uploaded_by.get_full_name() or obj.uploaded_by.username