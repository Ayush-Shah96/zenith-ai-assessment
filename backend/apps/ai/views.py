from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from apps.core.permissions import IsSalesStaff
from services.vertex_ai.gemini_service import GeminiService
from services.vertex_ai.vision_service import VisionService
from services.vertex_ai.tool_service import BusinessToolService

SYSTEM_PROMPT = """
You are Zenith AI, an internal sales copilot.
Rules:
1. Never invent company data, prices, inventory, customer data, employee data, quotes, or citations.
2. Use authoritative business tools for structured facts.
3. Distinguish facts from recommendations.
4. Say clearly when information is unavailable.
5. Never claim a document was consulted unless the retrieval layer returned it.
6. Commercial actions require human confirmation.
"""

class ChatView(APIView):
    permission_classes = [IsSalesStaff]

    def post(self, request):
        message = (request.data.get("message") or "").strip()
        if not message:
            return Response({"detail": "message is required"}, status=400)

        # Tool-first path for obvious structured business lookups.
        lowered = message.lower()
        tool_events = []
        business_context = {}

        try:
            if "inventory" in lowered or "stock" in lowered:
                # Keep generic requests explicit; without a product ID/name we do not guess.
                tool_events.append({"type": "tool", "name": "get_inventory", "status": "requires_product"})
            if "price" in lowered or "rate" in lowered:
                tool_events.append({"type": "tool", "name": "get_product_price", "status": "requires_product"})
            gemini = GeminiService()
            result = gemini.generate(
                f"{SYSTEM_PROMPT}\n\nUser request:\n{message}\n\n"
                "For this request, respond only with information supported by the prompt context "
                "and explicitly state when internal tools or RAG are required."
            )
            return Response({
                "answer": result.text,
                "model": result.model,
                "sources": [],
                "tool_events": tool_events,
                "grounding": "tool_or_rag_required_for_structured_business_facts",
            })
        except RuntimeError as exc:
            return Response({
                "answer": None,
                "detail": str(exc),
                "tool_events": tool_events,
                "grounding": "unavailable",
            }, status=503)

class ImageAnalysisView(APIView):
    permission_classes = [IsSalesStaff]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "file is required"}, status=400)
        allowed = {"image/jpeg", "image/png", "image/webp"}
        if upload.content_type not in allowed:
            return Response({"detail": "Unsupported file type."}, status=400)
        if upload.size > 10 * 1024 * 1024:
            return Response({"detail": "File exceeds the 10 MB limit."}, status=400)

        prompt = (
            f"{SYSTEM_PROMPT}\n"
            "Analyze this chemical/product image. Extract only visible information. "
            "Return detected product name, CAS number, manufacturer, purity, packaging, "
            "visible specifications, confidence and verification warnings. "
            "Do not infer unavailable commercial facts."
        )
        try:
            result = VisionService().analyze_image(upload.read(), upload.content_type, prompt)
            return Response(result)
        except RuntimeError as exc:
            return Response({"detail": str(exc)}, status=503)

class RFQAnalysisView(APIView):
    permission_classes = [IsSalesStaff]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "file is required"}, status=400)
        return Response({
            "status": "scaffolded",
            "message": "RFQ extraction service is wired as an explicit phase boundary; connect document extraction + Gemini structured output here.",
            "filename": upload.name,
        }, status=501)

class ProductMatchView(APIView):
    permission_classes = [IsSalesStaff]
    def post(self, request):
        requirements = request.data.get("requirements")
        if not requirements:
            return Response({"detail": "requirements is required"}, status=400)
        return Response({
            "status": "scaffolded",
            "message": "Product matching should combine structured requirements, catalogue data and approved RAG context.",
            "requirements": requirements,
        }, status=501)
