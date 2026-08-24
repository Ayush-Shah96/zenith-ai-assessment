# Zenith AI

Zenith AI is a production-style MVP of an AI-native internal sales and chemical intelligence platform for a chemical distribution/trading company.

It is designed as an interview/portfolio project and uses **synthetic demo data**. The core architecture deliberately separates:

- **authoritative business data** in Django/SQLite
- **company knowledge** in the RAG layer
- **reasoning/orchestration** in Gemini
- **commercial actions** behind explicit human review

## Included in this ZIP

### Phase 1 implemented
- Django + Django REST Framework backend
- SQLite database
- JWT authentication with SimpleJWT
- Role-based access: SALES, MANAGER, ADMIN
- Products
- Customers
- Price Book + price history
- Inventory
- Sales activities + follow-ups
- Quotes + quote items
- Employees
- Dashboard analytics
- Demo seed data
- Responsive React/Vite frontend
- React Router
- Tailwind CSS
- Lucide icons
- Recharts
- TanStack Query
- Axios
- Command palette UI shell

### AI architecture included
The backend contains dedicated AI service modules for:
- Gemini text / structured generation
- Vertex RAG abstraction
- multimodal vision
- voice pipeline abstraction
- controlled business-data tools

These services fail explicitly when cloud configuration is missing rather than fabricating responses.

## Architecture

```text
                        Zenith AI
                            |
              +-------------+-------------+
              |                           |
        React / Vite                Django / DRF
              |                           |
        TanStack Query              JWT + RBAC
              |                           |
              +-------------+-------------+
                            |
                    Domain / Services
                            |
       +--------------------+---------------------+
       |                    |                     |
   Business DB          AI Services          File Storage
    SQLite               Gemini                  /media
       |              Vertex RAG
       |              Vision / Voice
       |
 Products / Prices / Inventory / Customers
 Quotes / Activities / Employees
```

## AI trust boundary

```text
User
 |
 v
Gemini / orchestration
 |
 +--> RAG service -----------------> approved internal documents
 |
 +--> Tool service ----------------> Django ORM / business DB
 |
 +--> Vision service --------------> image understanding
 |
 +--> Voice service ---------------> STT/TTS adapter
 |
 v
Grounded response / draft action
```

The LLM is never the source of truth for prices, inventory, customers, employees, quotes, or other structured business facts.

## Project layout

```text
backend/
  manage.py
  config/
  apps/
    accounts/
    core/
    products/
    customers/
    pricing/
    inventory/
    sales/
    quotes/
    knowledge/
    ai/
  services/
    vertex_ai/

frontend/
  src/
    api/
    components/
    layouts/
    pages/
    router/
    lib/
```

## Local setup

### Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Backend runs on `http://127.0.0.1:8000`.

Demo admin:
- username: `admin@zenith.local`
- password: `Admin123!`

Demo sales:
- username: `sales@zenith.local`
- password: `Sales123!`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on the Vite port printed in the terminal, normally `http://localhost:5173`.

## Environment variables

Copy:

```bash
cp backend/.env.example backend/.env
```

On Windows, copy the file manually.

Cloud AI settings are optional for the Phase 1 business modules. AI endpoints intentionally return a clear configuration error if Gemini/Vertex services are not configured.

## Google Cloud / Gemini

The service layer is prepared around the Google Gen AI SDK with Vertex AI.

Recommended configuration shape:

```env
GOOGLE_CLOUD_PROJECT=
GOOGLE_CLOUD_LOCATION=global
GOOGLE_GENAI_USE_VERTEXAI=True
GOOGLE_APPLICATION_CREDENTIALS=
GEMINI_MODEL=gemini-2.5-flash
VERTEX_AI_RAG_CORPUS=
```

Do not commit credentials.

## API

Auth:
- `POST /api/auth/token/`
- `POST /api/auth/token/refresh/`
- `GET /api/auth/me/`

Business modules:
- `/api/products/`
- `/api/prices/`
- `/api/inventory/`
- `/api/customers/`
- `/api/quotes/`
- `/api/sales-activities/`
- `/api/employees/`
- `/api/dashboard/`

AI:
- `/api/ai/chat/`
- `/api/ai/analyze-image/`
- `/api/ai/analyze-rfq/`
- `/api/ai/product-match/`

## Seed data

The `seed_demo_data` command creates fictional records:
- 20 products
- product categories
- 10 customers
- employees
- current and historical prices
- inventory records
- sales activities
- follow-ups
- quotes

All demo records are synthetic.

## Testing

```bash
cd backend
python manage.py test
```

The repository contains authorization and business-layer tests and an AI tool authorization test.

## Future phases

1. Vertex RAG document indexing and source citations
2. Gemini function calling with strict tool schemas
3. RFQ extraction and product matching
4. Gemini multimodal image analysis
5. Google Cloud speech-to-text / text-to-speech adapters
6. quote approval workflow
7. richer analytics
8. AI evaluation suite and observability

## Portfolio flagship workflow

The intended end-to-end demo is:

```text
Image
  -> Gemini vision
  -> internal product match
  -> approved documents / RAG sources
  -> price tool
  -> inventory tool
  -> voice question
  -> draft quote
  -> human approval
```

That workflow is intentionally decomposed into auditable services instead of one generic chatbot.

## Screenshots

Add project screenshots here before publishing the portfolio repository.
