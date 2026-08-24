import re

from apps.knowledge.models import Document


class KnowledgeSearchService:
    """
    Local development knowledge retrieval service.

    Searches only PUBLISHED documents that have successfully extracted text.

    This is intentionally isolated from the AI layer so it can later be
    replaced by Vertex AI RAG Engine without changing the API/view contract.
    """

    @staticmethod
    def search(query: str, limit: int = 5):
        query = (query or "").strip()

        if not query:
            return []

        documents = (
            Document.objects
            .filter(
                status="PUBLISHED",
            )
            .select_related("product")
            .order_by("-published_at", "-updated_at")
        )

        terms = [
            term.lower()
            for term in re.findall(
                r"[A-Za-z0-9][A-Za-z0-9_-]+",
                query,
            )
            if len(term) >= 3
        ]

        if not terms:
            return []

        results = []

        for document in documents:
            searchable_text = " ".join(
                [
                    document.title or "",
                    document.category or "",
                    document.extracted_text or "",
                    (
                        document.product.name
                        if document.product
                        else ""
                    ),
                ]
            ).lower()

            if not searchable_text.strip():
                continue

            matched_terms = 0

            for term in terms:
                if term in searchable_text:
                    matched_terms += 1

            if matched_terms == 0:
                continue

            score = matched_terms / len(terms)

            excerpt = KnowledgeSearchService._make_excerpt(
                document.extracted_text,
                terms,
            )

            results.append(
                {
                    "document_id": document.id,
                    "title": document.title,
                    "category": document.category,
                    "version": document.version,
                    "product": (
                        document.product.name
                        if document.product
                        else None
                    ),
                    "score": round(score, 3),
                    "excerpt": excerpt,
                }
            )

        results.sort(
            key=lambda item: (
                -item["score"],
                item["title"].lower(),
            )
        )

        return results[:limit]

    @staticmethod
    def _make_excerpt(
        text: str,
        terms,
        max_length: int = 900,
    ):
        text = (text or "").strip()

        if not text:
            return ""

        lower_text = text.lower()

        positions = []

        for term in terms:
            position = lower_text.find(term)

            if position >= 0:
                positions.append(position)

        if not positions:
            return text[:max_length]

        position = min(positions)

        start = max(
            0,
            position - 250,
        )

        end = min(
            len(text),
            start + max_length,
        )

        excerpt = text[start:end].strip()

        if start > 0:
            excerpt = "..." + excerpt

        if end < len(text):
            excerpt = excerpt + "..."

        return excerpt