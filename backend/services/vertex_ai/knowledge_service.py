import re

from apps.knowledge.models import Document


class KnowledgeSearchService:
    """
    Lightweight local knowledge retrieval.

    This provides a working development RAG layer over extracted document
    text. The storage/retrieval interface is intentionally isolated so it
    can later be backed by Vertex AI RAG Engine without changing the AI view.
    """

    @staticmethod
    def search(
        query: str,
        limit: int = 5,
    ):
        query = (query or "").strip()

        if not query:
            return []

        published_documents = (
            Document.objects
            .filter(
                status="PUBLISHED",
            )
            .select_related(
                "product",
            )
        )

        query_terms = [
            term.lower()
            for term in re.findall(
                r"[A-Za-z0-9][A-Za-z0-9_-]+",
                query,
            )
            if len(term) >= 3
        ]

        if not query_terms:
            return []

        results = []

        for document in published_documents:
            searchable_text = (
                f"{document.title}\n"
                f"{document.category}\n"
                f"{document.extracted_text}"
            ).lower()

            matched_terms = sum(
                term in searchable_text
                for term in query_terms
            )

            if matched_terms == 0:
                continue

            score = (
                matched_terms
                / len(query_terms)
            )

            excerpt = KnowledgeSearchService._make_excerpt(
                document.extracted_text,
                query_terms,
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
                    "score": round(
                        score,
                        3,
                    ),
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

        positions = [
            lower_text.find(term)
            for term in terms
            if lower_text.find(term) >= 0
        ]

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