import csv
import io
from pathlib import Path

from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsAdmin
from .models import Document
from .serializers import DocumentSerializer


MAX_FILE_SIZE = 25 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
    ".csv",
    ".docx",
}


def extract_text_from_file(uploaded_file):
    """
    Extract searchable text from supported development formats.

    Supported:
    - PDF
    - TXT
    - Markdown
    - CSV
    - DOCX
    """

    filename = uploaded_file.name or ""
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension or 'unknown'}"
        )

    uploaded_file.seek(0)
    raw_bytes = uploaded_file.read()

    if extension in {".txt", ".md"}:
        return raw_bytes.decode(
            "utf-8",
            errors="replace",
        )

    if extension == ".csv":
        text = raw_bytes.decode(
            "utf-8",
            errors="replace",
        )

        rows = csv.reader(
            io.StringIO(text)
        )

        output = []

        for row in rows:
            output.append(" | ".join(row))

        return "\n".join(output)

    if extension == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError(
                "pypdf is required for PDF ingestion."
            ) from exc

        reader = PdfReader(
            io.BytesIO(raw_bytes)
        )

        pages = []

        for index, page in enumerate(
            reader.pages,
            start=1,
        ):
            page_text = page.extract_text() or ""

            if page_text.strip():
                pages.append(
                    f"[Page {index}]\n{page_text.strip()}"
                )

        return "\n\n".join(pages)

    if extension == ".docx":
        try:
            from docx import Document as DocxDocument
        except ImportError as exc:
            raise RuntimeError(
                "python-docx is required for DOCX ingestion."
            ) from exc

        doc = DocxDocument(
            io.BytesIO(raw_bytes)
        )

        paragraphs = [
            paragraph.text.strip()
            for paragraph in doc.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs)

    raise ValueError(
        "Unable to extract text from this file."
    )


class KnowledgeDocumentListCreateView(APIView):
    """
    Admin-only knowledge ingestion endpoint.
    """

    permission_classes = [IsAdmin]
    parser_classes = [
        MultiPartParser,
        FormParser,
    ]

    def get(self, request):
        documents = (
            Document.objects
            .select_related(
                "product",
                "uploaded_by",
            )
            .order_by("-created_at")
        )

        serializer = DocumentSerializer(
            documents,
            many=True,
        )

        return Response(
            serializer.data
        )

    def post(self, request):
        uploaded_file = request.FILES.get("file")

        if not uploaded_file:
            return Response(
                {
                    "detail": "file is required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if uploaded_file.size > MAX_FILE_SIZE:
            return Response(
                {
                    "detail": (
                        "File exceeds the 25 MB limit."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        extension = Path(
            uploaded_file.name
        ).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return Response(
                {
                    "detail": (
                        f"Unsupported file type '{extension}'. "
                        f"Allowed: "
                        f"{', '.join(sorted(ALLOWED_EXTENSIONS))}"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        title = (
            request.data.get("title")
            or Path(uploaded_file.name).stem
        )

        category = (
            request.data.get("category")
            or "General"
        )

        version = (
            request.data.get("version")
            or "1.0"
        )

        product_id = request.data.get(
            "product"
        ) or None

        document = Document(
            title=title,
            category=category,
            version=version,
            product_id=product_id,
            status="PROCESSING",
            uploaded_by=request.user,
            mime_type=(
                uploaded_file.content_type
                or "application/octet-stream"
            ),
            file_size=uploaded_file.size,
        )

        document.file = uploaded_file
        document.save()

        try:
            extracted_text = extract_text_from_file(
                uploaded_file
            )

            extracted_text = (
                extracted_text or ""
            ).strip()

            if not extracted_text:
                document.status = "FAILED"
                document.processing_error = (
                    "No readable text could be extracted "
                    "from this document."
                )
                document.save(
                    update_fields=[
                        "status",
                        "processing_error",
                        "updated_at",
                    ]
                )

                return Response(
                    DocumentSerializer(
                        document
                    ).data,
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )

            document.extracted_text = extracted_text
            document.status = "INDEXED"
            document.indexed_at = timezone.now()
            document.processing_error = ""
            document.save(
                update_fields=[
                    "extracted_text",
                    "status",
                    "indexed_at",
                    "processing_error",
                    "updated_at",
                ]
            )

            return Response(
                DocumentSerializer(
                    document
                ).data,
                status=status.HTTP_201_CREATED,
            )

        except Exception as exc:
            document.status = "FAILED"
            document.processing_error = str(exc)
            document.save(
                update_fields=[
                    "status",
                    "processing_error",
                    "updated_at",
                ]
            )

            return Response(
                {
                    "detail": (
                        "Document ingestion failed."
                    ),
                    "document": DocumentSerializer(
                        document
                    ).data,
                },
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )


class KnowledgeDocumentPublishView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            document = Document.objects.get(
                pk=pk
            )
        except Document.DoesNotExist:
            return Response(
                {
                    "detail": "Document not found."
                },
                status=404,
            )

        if not document.extracted_text.strip():
            return Response(
                {
                    "detail": (
                        "Document cannot be published "
                        "because it contains no extracted text."
                    )
                },
                status=400,
            )

        document.status = "PUBLISHED"
        document.published_at = timezone.now()
        document.save(
            update_fields=[
                "status",
                "published_at",
                "updated_at",
            ]
        )

        return Response(
            DocumentSerializer(
                document
            ).data
        )


class KnowledgeDocumentUnpublishView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            document = Document.objects.get(
                pk=pk
            )
        except Document.DoesNotExist:
            return Response(
                {
                    "detail": "Document not found."
                },
                status=404,
            )

        document.status = "INDEXED"
        document.published_at = None

        document.save(
            update_fields=[
                "status",
                "published_at",
                "updated_at",
            ]
        )

        return Response(
            DocumentSerializer(
                document
            ).data
        )


class KnowledgeDocumentDeleteView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        try:
            document = Document.objects.get(
                pk=pk
            )
        except Document.DoesNotExist:
            return Response(
                {
                    "detail": "Document not found."
                },
                status=404,
            )

        document.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )