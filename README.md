# UGC Video Generator

Gerador de vídeos UGC (User Generated Content) com IA.

## Status

- [x] **Fase 1**: Backend Core (FastAPI + PostgreSQL + Redis + Celery)
- [x] **Fase 2**: Sistema de Avatares (12 avatares, 8 nichos)
- [ ] **Fase 3**: Frontend (Next.js + shadcn/ui)
- [ ] **Fase 4**: Polish
- [ ] **Fase 5**: Monetização

## Quick Start (Backend)

```bash
cd backend

# Configurar credenciais
cp .env.example .env
# Editar .env com suas API keys

# Subir com Docker
docker-compose up -d

# Verificar
curl http://localhost:8000/health
```

## API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | /api/generate | Cria job de geração |
| GET | /api/jobs/{id} | Status do job |
| GET | /api/avatars | Lista avatares |
| GET | /api/niches | Lista nichos |

## Documentação

- API Docs: http://localhost:8000/docs
- Plano completo: [PLANO_SAAS.md](./PLANO_SAAS.md)

## Stack

- **Backend**: FastAPI, PostgreSQL, Redis, Celery
- **APIs**: OpenAI (GPT-4o, GPT-4.1), Cloudinary, Kie.ai (Nanobanana, VEO 3)
- **Frontend** (futuro): Next.js, shadcn/ui, Tailwind CSS
