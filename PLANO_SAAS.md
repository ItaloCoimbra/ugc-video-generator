# UGC Video Generator SaaS - Plano de Implementação

---

## STATUS ATUAL DA IMPLEMENTAÇÃO

| Fase | Status | Descrição |
|------|--------|-----------|
| **Fase 1: Backend Core** | ✅ COMPLETA | FastAPI + PostgreSQL + Redis + Celery |
| **Fase 2: Sistema de Avatares** | ✅ COMPLETA | 12 avatares, 8 nichos, endpoints, seleção automática |
| **Fase 3: Frontend** | ⏳ PENDENTE | Next.js + shadcn/ui |
| **Fase 4: Polish** | ⏳ PENDENTE | Tratamento de erros, validações |
| **Fase 5: Monetização** | ⏳ PENDENTE | Auth, créditos, dashboard |

### O que foi implementado:

**Backend (37 arquivos em `backend/`):**
- ✅ FastAPI app com CORS configurado
- ✅ PostgreSQL com SQLAlchemy 2.0 async
- ✅ Redis + Celery para jobs assíncronos
- ✅ Pipeline completo: Cloudinary → OpenAI → Kie.ai
- ✅ Endpoints: `/api/generate`, `/api/jobs/{id}`, `/api/avatars`, `/api/niches`
- ✅ 12 avatares pré-configurados com metadata
- ✅ 8 nichos com diálogos de exemplo
- ✅ Seleção automática de avatar por nicho (modo minimal)
- ✅ Docker Compose para deploy

### Para continuar na VPS:

```bash
# 1. Clone o repositório
git clone <seu-repo> ugc-video
cd ugc-video/backend

# 2. Configure as API keys
cp .env.example .env
nano .env  # Preencha com suas credenciais

# 3. Suba com Docker Compose
docker-compose up -d

# 4. Verifique os logs
docker-compose logs -f api
docker-compose logs -f worker

# 5. Teste a API
curl http://localhost:8000/health
curl http://localhost:8000/api/niches
```

### Próximo passo: Fase 3 (Frontend)

---

## Visão do Produto

**Proposta de valor**: Gere vídeos UGC para seus produtos em minutos, sem contratar influenciadores.

**Público-alvo**: Donos de e-commerce, social media managers, afiliados, agências de marketing.

---

## Decisões de Produto

| Aspecto | Decisão |
|---------|---------|
| **Modos de uso** | Ultra-mínimo + Guiado |
| **Personagens** | Banco de avatares pré-gerados por IA |
| **Frontend** | Next.js + shadcn/ui (Vercel) |
| **Backend** | FastAPI (VPS) |
| **Storage** | Download local (sem persistir vídeos) |
| **Auth/Pagamentos** | Depois (foco no core primeiro) |
| **Monetização futura** | Sistema de créditos |
| **UX de espera** | Polling com progress bar |

---

## Modos de Uso

### Modo Ultra-Mínimo
Usuário fornece o mínimo, sistema decide o resto.

**Input:**
- `product_image` (upload ou URL) - obrigatório
- `niche` (dropdown) - obrigatório
- `aspect_ratio` (9:16 | 16:9 | 1:1) - default: 9:16

**Sistema infere:**
- Avatar (baseado no nicho)
- Cenário (baseado no nicho)
- Tom de voz (baseado no nicho)
- Script (gerado por IA)

### Modo Guiado
Usuário tem controle sobre as escolhas principais.

**Input:**
- `product_image` (upload ou URL) - obrigatório
- `avatar_id` (galeria de avatares) - obrigatório
- `setting` (dropdown: quarto, cozinha, escritório, ao ar livre, etc.)
- `tone` (dropdown: casual, entusiasta, profissional, divertido)
- `aspect_ratio` (9:16 | 16:9 | 1:1) - default: 9:16

---

## Nichos Suportados

| Nicho | Cenários típicos | Tom sugerido |
|-------|------------------|--------------|
| skincare | banheiro, quarto | casual, entusiasta |
| tech | escritório, mesa de trabalho | profissional, casual |
| fitness | academia, ao ar livre | entusiasta, motivacional |
| food | cozinha, restaurante | casual, divertido |
| fashion | quarto, loja, rua | casual, estiloso |
| lifestyle | sala, quarto, ao ar livre | casual, amigável |
| home | sala, cozinha, quarto | casual, acolhedor |
| beauty | banheiro, penteadeira | entusiasta, profissional |

---

## Sistema de Avatares

### Estrutura de dados
```json
{
  "id": "avatar_001",
  "name": "Sofia - Casual",
  "image_url": "https://res.cloudinary.com/.../sofia.png",
  "description": "Young woman, 25-30, casual style, friendly expression",
  "tags": ["female", "young", "casual", "friendly"],
  "niches": ["skincare", "lifestyle", "fashion", "food"],
  "settings_affinity": ["quarto", "sala", "cozinha"]
}
```

### Seleção automática (modo ultra-mínimo)
1. Filtrar avatares pelo nicho selecionado
2. Se múltiplos disponíveis, escolher aleatoriamente
3. Cenário baseado em `settings_affinity` do avatar + nicho

### Quantidade inicial
- 10-15 avatares com diversidade (gênero, idade, estilo)
- Expandir baseado em feedback e uso

---

## Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vercel)                        │
│          Next.js + shadcn/ui + React Query                  │
│                                                             │
│   /                  → Landing page                         │
│   /generate          → Formulário de geração                │
│   /generate/[jobId]  → Progresso + resultado                │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (VPS)                            │
│               FastAPI + Redis + PostgreSQL                  │
│                                                             │
│   POST /api/generate       → Cria job, retorna job_id       │
│   GET  /api/jobs/{id}      → Status e progresso do job      │
│   GET  /api/avatars        → Lista avatares disponíveis     │
│   GET  /api/avatars/{id}   → Detalhes de um avatar          │
│   GET  /api/niches         → Lista nichos com metadata      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    WORKER (mesmo VPS)                       │
│              Celery/RQ processando fila Redis               │
│                                                             │
│   1. Upload Cloudinary (se necessário)                      │
│   2. GPT-4o Vision (análise de imagens)                     │
│   3. GPT-4.1 (geração de prompts)                           │
│   4. Kie.ai Nanobanana (geração de imagem)                  │
│   5. Kie.ai VEO 3 (geração de vídeo)                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Stack Técnico

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **UI**: shadcn/ui + Tailwind CSS
- **State**: React Query (TanStack Query)
- **Forms**: React Hook Form + Zod
- **Deploy**: Vercel

### Backend
- **Framework**: FastAPI
- **Task Queue**: Celery + Redis (ou RQ)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Deploy**: VPS (Docker Compose)

### APIs Externas
- **Cloudinary**: Upload/hospedagem de imagens
- **OpenAI**: GPT-4o (visão) + GPT-4.1 (prompts)
- **Kie.ai**: Nanobanana (imagem) + VEO 3 (vídeo)

---

## Estrutura de Pastas

### Backend
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app
│   ├── config.py                  # Settings
│   ├── database.py                # PostgreSQL connection
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── job.py                 # Job model (SQLAlchemy)
│   │   └── avatar.py              # Avatar model
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── generate.py            # Request/Response schemas
│   │   ├── job.py                 # Job status schemas
│   │   └── avatar.py              # Avatar schemas
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── generate.py            # POST /api/generate
│   │   ├── jobs.py                # GET /api/jobs/{id}
│   │   ├── avatars.py             # GET /api/avatars
│   │   └── niches.py              # GET /api/niches
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── cloudinary_service.py
│   │   ├── openai_vision.py
│   │   ├── openai_prompts.py
│   │   ├── kie_image.py
│   │   ├── kie_video.py
│   │   └── avatar_service.py      # Lógica de seleção de avatar
│   │
│   ├── workers/
│   │   ├── __init__.py
│   │   └── generate_worker.py     # Task Celery/RQ
│   │
│   ├── prompts/
│   │   ├── __init__.py
│   │   ├── image_analysis.py
│   │   ├── prompt_generator.py
│   │   └── script_generator.py    # NOVO: gera script baseado em nicho
│   │
│   └── data/
│       ├── avatars.json           # Banco de avatares
│       └── niches.json            # Metadata de nichos
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

### Frontend
```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx               # Landing
│   │   ├── generate/
│   │   │   ├── page.tsx           # Formulário
│   │   │   └── [jobId]/
│   │   │       └── page.tsx       # Progresso + resultado
│   │   └── api/                   # (opcional, proxy)
│   │
│   ├── components/
│   │   ├── ui/                    # shadcn components
│   │   ├── generate-form.tsx
│   │   ├── avatar-gallery.tsx
│   │   ├── progress-tracker.tsx
│   │   └── video-preview.tsx
│   │
│   ├── lib/
│   │   ├── api.ts                 # Fetch helpers
│   │   └── utils.ts
│   │
│   └── types/
│       └── index.ts
│
├── package.json
├── tailwind.config.js
└── next.config.js
```

---

## Fluxo de Geração

### 1. Usuário submete formulário
```
POST /api/generate
{
  "mode": "minimal" | "guided",
  "product_image_url": "https://...",
  "niche": "skincare",           // modo minimal
  "avatar_id": "avatar_001",     // modo guided
  "setting": "quarto",           // modo guided
  "tone": "casual",              // modo guided
  "aspect_ratio": "9:16"
}
```

### 2. Backend cria job
```json
{
  "job_id": "uuid-xxx",
  "status": "queued",
  "progress": 0,
  "current_step": "queued"
}
```

### 3. Worker processa job
Etapas com progresso:

| Step | Progresso | Descrição |
|------|-----------|-----------|
| queued | 0% | Aguardando processamento |
| uploading | 10% | Upload para Cloudinary |
| analyzing | 25% | Análise com GPT-4o Vision |
| generating_prompts | 40% | Geração de prompts com GPT-4.1 |
| creating_image | 60% | Geração de imagem (Nanobanana) |
| creating_video | 80% | Geração de vídeo (VEO 3) |
| completed | 100% | Pronto para download |
| failed | - | Erro (com mensagem) |

### 4. Frontend faz polling
```
GET /api/jobs/{job_id}
{
  "job_id": "uuid-xxx",
  "status": "creating_video",
  "progress": 80,
  "current_step": "creating_video",
  "step_message": "Gerando vídeo...",
  "result": null
}
```

### 5. Job completo
```json
{
  "job_id": "uuid-xxx",
  "status": "completed",
  "progress": 100,
  "result": {
    "image_url": "https://tempfile.aiquickdraw.com/...",
    "video_url": "https://tempfile.aiquickdraw.com/...",
    "image_prompt": "...",
    "video_prompt": "..."
  }
}
```

---

## Schemas de API

### GenerateRequest
```python
class GenerateMode(str, Enum):
    MINIMAL = "minimal"
    GUIDED = "guided"

class GenerateRequest(BaseModel):
    mode: GenerateMode
    product_image_url: str
    aspect_ratio: str = "9:16"

    # Modo minimal
    niche: Optional[str] = None

    # Modo guided
    avatar_id: Optional[str] = None
    setting: Optional[str] = None
    tone: Optional[str] = None
```

### JobResponse
```python
class JobStatus(str, Enum):
    QUEUED = "queued"
    UPLOADING = "uploading"
    ANALYZING = "analyzing"
    GENERATING_PROMPTS = "generating_prompts"
    CREATING_IMAGE = "creating_image"
    CREATING_VIDEO = "creating_video"
    COMPLETED = "completed"
    FAILED = "failed"

class JobResult(BaseModel):
    image_url: str
    video_url: str
    image_prompt: str
    video_prompt: str

class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    progress: int
    current_step: str
    step_message: Optional[str] = None
    result: Optional[JobResult] = None
    error: Optional[str] = None
```

---

## Database Schema

### Jobs Table
```sql
CREATE TABLE jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    status VARCHAR(50) NOT NULL DEFAULT 'queued',
    progress INTEGER NOT NULL DEFAULT 0,
    current_step VARCHAR(50),
    step_message TEXT,

    -- Input
    mode VARCHAR(20) NOT NULL,
    product_image_url TEXT NOT NULL,
    niche VARCHAR(50),
    avatar_id VARCHAR(50),
    setting VARCHAR(50),
    tone VARCHAR(50),
    aspect_ratio VARCHAR(10) DEFAULT '9:16',

    -- Result
    result_image_url TEXT,
    result_video_url TEXT,
    image_prompt TEXT,
    video_prompt TEXT,
    error TEXT,

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);
```

---

## Geração de Script (modo minimal)

Quando usuário não fornece script, o sistema gera um baseado no nicho.

### Prompt para GPT-4.1
```
Gere um script curto (1-2 frases) para um vídeo UGC de {niche}.
O script deve ser em primeira pessoa, natural, como se fosse um review autêntico.
Tom: {tone}
Produto: {product_description}

Exemplos por nicho:
- skincare: "Gente, esse produto mudou minha rotina de skincare!"
- tech: "Finalmente achei um gadget que realmente funciona."
- fitness: "Esse produto tá me ajudando demais nos treinos!"
```

---

## Docker Compose (VPS)

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/ugc
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  worker:
    build: .
    command: celery -A app.workers worker -l info
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/ugc
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    volumes:
      - pgdata:/var/lib/postgresql/data
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=ugc

  redis:
    image: redis:7-alpine

volumes:
  pgdata:
```

---

## Credenciais Necessárias

| Serviço | Onde obter | Uso |
|---------|------------|-----|
| **OpenAI** | platform.openai.com | GPT-4o Vision + GPT-4.1 |
| **Cloudinary** | cloudinary.com | Upload de imagens |
| **Kie.ai** | kie.ai | Nanobanana + VEO 3 |

---

## Próximos Passos (Ordem de Implementação)

### Fase 1: Backend Core
1. Setup FastAPI + PostgreSQL + Redis
2. Endpoint POST /api/generate
3. Worker com pipeline de geração
4. Endpoint GET /api/jobs/{id}

### Fase 2: Sistema de Avatares
1. Gerar 10-15 avatares com IA
2. Criar avatars.json com metadata
3. Endpoints /api/avatars
4. Lógica de seleção por nicho

### Fase 3: Frontend
1. Setup Next.js + shadcn/ui
2. Página de geração (formulário)
3. Seletor de modo (minimal/guided)
4. Galeria de avatares (modo guided)
5. Página de progresso com polling
6. Preview + download do resultado

### Fase 4: Polish
1. Tratamento de erros
2. Validações
3. Loading states
4. Responsividade
5. SEO básico

### Fase 5: Monetização (futuro)
1. Auth (Clerk/NextAuth)
2. Stripe (créditos)
3. Dashboard do usuário
4. Histórico de gerações

---

## Estimativa de Custos por Geração

| Serviço | Custo aproximado |
|---------|------------------|
| Cloudinary | Grátis (até 25GB/mês) |
| OpenAI GPT-4o | ~$0.01-0.03 |
| OpenAI GPT-4.1 | ~$0.01-0.02 |
| Kie.ai Nanobanana | ~$0.10-0.20 |
| Kie.ai VEO 3 | ~$0.30-0.50 |
| **Total** | ~$0.50-0.75 por vídeo |

**Margem sugerida**: Vender crédito por $2-3 cada.
