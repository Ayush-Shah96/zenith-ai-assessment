class VertexRAGService:
    """
    Service boundary for Vertex AI RAG Engine integration.

    The Django application depends on this interface rather than placing
    provider-specific retrieval code inside views.
    """

    def __init__(self, corpus_name=None):
        self.corpus_name = corpus_name

    def query(self, query: str, *, top_k: int = 5):
        if not self.corpus_name:
            raise RuntimeError(
                "VERTEX_AI_RAG_CORPUS is not configured. RAG retrieval is unavailable."
            )
        raise NotImplementedError(
            "Configure Vertex AI RAG corpus integration in this adapter before production use."
        )

    def index_document(self, file_uri: str, *, metadata=None):
        if not self.corpus_name:
            raise RuntimeError(
                "VERTEX_AI_RAG_CORPUS is not configured. RAG indexing is unavailable."
            )
        raise NotImplementedError(
            "Configure Vertex AI RAG corpus ingestion in this adapter before production use."
        )
