# Zenith AI Architecture

## Core principle

Zenith AI separates reasoning from authority.

### RAG
Used for:
- brochures
- TDS/SDS
- product catalogues
- approved internal sales material
- general company knowledge

### Business tools
Used for:
- price
- price history
- inventory
- customers
- employees
- quotes
- sales activity
- payment/receivables data

## Request lifecycle

```text
Frontend
  -> DRF endpoint
  -> permission check
  -> orchestration/service
  -> Gemini reasoning
  -> tool service / RAG adapter
  -> structured evidence
  -> response with grounding metadata
```

## Security boundary

All AI endpoints authenticate the user before tool access. Sensitive business data should be exposed only through authorized tool methods.
