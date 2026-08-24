from django.urls import path
from .views import ChatView, ImageAnalysisView, RFQAnalysisView, ProductMatchView

urlpatterns = [
    path("chat/", ChatView.as_view()),
    path("analyze-image/", ImageAnalysisView.as_view()),
    path("analyze-rfq/", RFQAnalysisView.as_view()),
    path("product-match/", ProductMatchView.as_view()),
]
