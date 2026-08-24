from django.urls import path

from .views import (
    KnowledgeDocumentDeleteView,
    KnowledgeDocumentListCreateView,
    KnowledgeDocumentPublishView,
    KnowledgeDocumentUnpublishView,
)


urlpatterns = [
    path(
        "",
        KnowledgeDocumentListCreateView.as_view(),
        name="knowledge-documents",
    ),
    path(
        "<int:pk>/publish/",
        KnowledgeDocumentPublishView.as_view(),
        name="knowledge-document-publish",
    ),
    path(
        "<int:pk>/unpublish/",
        KnowledgeDocumentUnpublishView.as_view(),
        name="knowledge-document-unpublish",
    ),
    path(
        "<int:pk>/",
        KnowledgeDocumentDeleteView.as_view(),
        name="knowledge-document-delete",
    ),
]