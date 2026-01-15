# UGC Video Generator - Plano de Implementação Completo

## Decisões
- **Stack:** Python + FastAPI
- **APIs de geração:** Kie.ai (Nanobanana + VEO 3)
- **Persistência:** Nenhuma (retorna direto)
- **Input:** Flexível (0/1/2 imagens + descrições)

---

## Estrutura de Pastas

```
ugc_video_generator/
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app + endpoint /generate
│   ├── config.py               # Settings (env vars)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── request.py          # GenerateRequest
│   │   └── response.py         # GenerateResponse
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── cloudinary_service.py   # Upload de imagens
│   │   ├── openai_vision.py        # GPT-4o - análise de imagens
│   │   ├── openai_prompts.py       # GPT-4.1 - geração de prompts
│   │   ├── kie_image.py            # Nanobanana - geração de imagem
│   │   └── kie_video.py            # VEO 3 - geração de vídeo
│   │
│   └── prompts/
│       ├── __init__.py
│       ├── image_analysis.py   # System prompt GPT-4o
│       └── prompt_generator.py # System prompt GPT-4.1
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## Fluxo de Execução

```
POST /generate
     │
     ├─► 1. Upload Cloudinary (se URLs externas)
     │
     ├─► 2. GPT-4o Vision (analisa imagens → YAML)
     │
     ├─► 3. GPT-4.1 (gera image_prompt + video_prompt)
     │
     ├─► 4. Kie.ai Nanobanana (gera imagem, polling)
     │
     └─► 5. Kie.ai VEO 3 (gera vídeo, polling)
           │
           ▼
     { image_url, video_url, image_prompt, video_prompt }
```

---

## APIs e Endpoints Kie.ai

| Serviço | Método | Endpoint | Condição de Sucesso |
|---------|--------|----------|---------------------|
| **Nanobanana** | POST | `https://api.kie.ai/api/v1/jobs/createTask` | - |
| **Nanobanana** | GET | `https://api.kie.ai/api/v1/jobs/recordInfo?taskId=xxx` | `state == "success"` |
| **VEO 3** | POST | `https://api.kie.ai/api/v1/veo/generate` | - |
| **VEO 3** | GET | `https://api.kie.ai/api/v1/veo/record-info?taskId=xxx` | `successFlag == 1` |

---

## Código dos Arquivos

### 1. `requirements.txt`
```
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
httpx>=0.26.0
openai>=1.12.0
cloudinary>=1.38.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
python-multipart>=0.0.6
python-dotenv>=1.0.0
```

---

### 2. `.env.example`
```
OPENAI_API_KEY=sk-...
CLOUDINARY_CLOUD_NAME=...
CLOUDINARY_API_KEY=...
CLOUDINARY_API_SECRET=...
KIE_AI_API_KEY=...
```

---

### 3. `app/__init__.py`
```python
# empty
```

---

### 4. `app/config.py`
```python
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str

    # Cloudinary
    cloudinary_cloud_name: str
    cloudinary_api_key: str
    cloudinary_api_secret: str

    # Kie.ai
    kie_ai_api_key: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
```

---

### 5. `app/models/__init__.py`
```python
from .request import GenerateRequest
from .response import GenerateResponse

__all__ = ["GenerateRequest", "GenerateResponse"]
```

---

### 6. `app/models/request.py`
```python
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class AspectRatio(str, Enum):
    PORTRAIT = "9:16"
    LANDSCAPE = "16:9"
    SQUARE = "1:1"


class GenerateRequest(BaseModel):
    # Imagens de referência (opcionais)
    character_image_url: Optional[str] = Field(
        default=None,
        description="URL da imagem de referência do personagem"
    )
    product_image_url: Optional[str] = Field(
        default=None,
        description="URL da imagem de referência do produto"
    )

    # Descrições (obrigatórias)
    character_description: str = Field(
        ...,
        description="Descrição do personagem para o vídeo"
    )
    setting_description: str = Field(
        ...,
        description="Descrição do cenário/ambiente"
    )

    # Opcionais
    video_dialogue: Optional[str] = Field(
        default=None,
        description="Diálogo/fala do personagem no vídeo"
    )
    aspect_ratio: AspectRatio = Field(
        default=AspectRatio.PORTRAIT,
        description="Proporção do vídeo: 9:16, 16:9, ou 1:1"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "character_image_url": "https://example.com/character.jpg",
                "product_image_url": "https://example.com/product.jpg",
                "character_description": "Young woman with long brown hair, casual style",
                "setting_description": "Modern kitchen with natural lighting",
                "video_dialogue": "This product changed my life!",
                "aspect_ratio": "9:16"
            }
        }
```

---

### 7. `app/models/response.py`
```python
from pydantic import BaseModel, Field
from typing import Optional


class GenerateResponse(BaseModel):
    success: bool = Field(..., description="Se a geração foi bem sucedida")
    image_url: Optional[str] = Field(None, description="URL da imagem gerada")
    video_url: Optional[str] = Field(None, description="URL do vídeo gerado")
    image_prompt: Optional[str] = Field(None, description="Prompt usado para gerar a imagem")
    video_prompt: Optional[str] = Field(None, description="Prompt usado para gerar o vídeo")
    error: Optional[str] = Field(None, description="Mensagem de erro, se houver")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "image_url": "https://tempfile.aiquickdraw.com/...",
                "video_url": "https://tempfile.aiquickdraw.com/...",
                "image_prompt": "Take the product in the image...",
                "video_prompt": "dialogue, the character in the video says...",
                "error": None
            }
        }
```

---

### 8. `app/services/__init__.py`
```python
from .cloudinary_service import CloudinaryService
from .openai_vision import OpenAIVisionService
from .openai_prompts import OpenAIPromptsService
from .kie_image import KieImageService
from .kie_video import KieVideoService

__all__ = [
    "CloudinaryService",
    "OpenAIVisionService",
    "OpenAIPromptsService",
    "KieImageService",
    "KieVideoService"
]
```

---

### 9. `app/services/cloudinary_service.py`
```python
import cloudinary
import cloudinary.uploader
from app.config import settings


class CloudinaryService:
    def __init__(self):
        cloudinary.config(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret
        )

    async def upload_from_url(self, url: str) -> str:
        """
        Faz upload de uma imagem a partir de uma URL externa.
        Retorna a URL hospedada no Cloudinary.
        """
        if not url:
            return None

        # Se já é uma URL do Cloudinary, retorna direto
        if "cloudinary.com" in url:
            return url

        try:
            result = cloudinary.uploader.upload(
                url,
                folder="ugc_video_generator",
                resource_type="image"
            )
            return result.get("secure_url")
        except Exception as e:
            raise Exception(f"Erro ao fazer upload para Cloudinary: {str(e)}")
```

---

### 10. `app/services/openai_vision.py`
```python
from openai import AsyncOpenAI
from app.config import settings
from app.prompts.image_analysis import IMAGE_ANALYSIS_PROMPT


class OpenAIVisionService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def analyze_images(
        self,
        character_url: str = None,
        product_url: str = None
    ) -> str:
        """
        Analisa imagens com GPT-4o Vision e retorna descrição em YAML.
        """
        # Monta lista de imagens disponíveis
        image_contents = []

        if character_url:
            image_contents.append({
                "type": "image_url",
                "image_url": {"url": character_url, "detail": "high"}
            })

        if product_url:
            image_contents.append({
                "type": "image_url",
                "image_url": {"url": product_url, "detail": "high"}
            })

        # Se não tem imagens, retorna vazio
        if not image_contents:
            return ""

        # Monta o conteúdo da mensagem
        content = [
            {"type": "text", "text": IMAGE_ANALYSIS_PROMPT},
            *image_contents
        ]

        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                "role": "user",
                "content": content
            }],
            max_tokens=1000
        )

        return response.choices[0].message.content
```

---

### 11. `app/services/openai_prompts.py`
```python
import json
from openai import AsyncOpenAI
from app.config import settings
from app.prompts.prompt_generator import PROMPT_GENERATOR_SYSTEM


class OpenAIPromptsService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def generate_prompts(
        self,
        image_analysis: str,
        character_description: str,
        setting_description: str,
        video_dialogue: str = None,
        aspect_ratio: str = "9:16"
    ) -> dict:
        """
        Gera prompts para imagem e vídeo usando GPT-4.1.
        Retorna: {"scenes": [{"scene": 0, "prompt": "..."}, {"scene": 1, "prompt": "..."}]}
        """

        user_prompt = f"""Your task: Create 1 image prompt and 1 video prompt as guided by your system guidelines.
Scene 0 will be the image prompt, and Scene 1 will be the video prompt.

Make sure that the reference product image is depicted as ACCURATELY as possible in the resulting images, especially all text.

***

Character description: {character_description}

Setting description: {setting_description}

Script Dialogue: {video_dialogue or "No dialogue specified"}

Aspect ratio: {aspect_ratio}

***
Description of the reference images are given below:

{image_analysis if image_analysis else "No reference images provided"}
"""

        response = await self.client.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": PROMPT_GENERATOR_SYSTEM},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=2000
        )

        content = response.choices[0].message.content
        return json.loads(content)
```

---

### 12. `app/services/kie_image.py`
```python
import httpx
import asyncio
import json
from app.config import settings


class KieImageService:
    """
    Serviço para geração de imagens via Kie.ai Nanobanana.

    Endpoints:
    - POST https://api.kie.ai/api/v1/jobs/createTask
    - GET  https://api.kie.ai/api/v1/jobs/recordInfo?taskId=xxx

    Polling: state == "success"
    """

    BASE_URL = "https://api.kie.ai/api/v1"

    def __init__(self):
        self.headers = {"Authorization": settings.kie_ai_api_key}

    async def create_image(
        self,
        prompt: str,
        character_ref: str = None,
        product_ref: str = None,
        aspect_ratio: str = "9:16"
    ) -> str:
        """
        Cria imagem via Nanobanana (google/nano-banana-edit).
        Retorna a URL da imagem gerada.
        """

        # Monta lista de URLs de referência
        image_urls = []
        if character_ref:
            image_urls.append(character_ref)
        if product_ref:
            image_urls.append(product_ref)

        async with httpx.AsyncClient(timeout=300) as client:
            # 1. Criar task
            create_response = await client.post(
                f"{self.BASE_URL}/jobs/createTask",
                headers=self.headers,
                json={
                    "model": "google/nano-banana-edit",
                    "input": {
                        "prompt": prompt,
                        "image_urls": image_urls,
                        "output_format": "png",
                        "image_size": aspect_ratio
                    }
                }
            )
            create_response.raise_for_status()
            task_id = create_response.json()["data"]["taskId"]

            # 2. Aguardar 20 segundos inicial (conforme n8n Wait node)
            await asyncio.sleep(20)

            # 3. Polling até success
            max_attempts = 60  # 5 minutos máximo (60 * 5s)
            attempts = 0

            while attempts < max_attempts:
                status_response = await client.get(
                    f"{self.BASE_URL}/jobs/recordInfo",
                    headers=self.headers,
                    params={"taskId": task_id}
                )
                status_response.raise_for_status()
                data = status_response.json()["data"]
                state = data.get("state", "")

                if state == "success":
                    result = json.loads(data["resultJson"])
                    return result["resultUrls"][0]
                elif "fail" in state.lower():
                    error_msg = data.get("failMsg", "Image generation failed")
                    raise Exception(f"Nanobanana error: {error_msg}")

                # Ainda processando
                await asyncio.sleep(5)
                attempts += 1

            raise Exception("Nanobanana timeout: Image generation took too long")
```

---

### 13. `app/services/kie_video.py`
```python
import httpx
import asyncio
from app.config import settings


class KieVideoService:
    """
    Serviço para geração de vídeos via Kie.ai VEO 3.

    Endpoints:
    - POST https://api.kie.ai/api/v1/veo/generate
    - GET  https://api.kie.ai/api/v1/veo/record-info?taskId=xxx

    Polling: successFlag == 1
    """

    BASE_URL = "https://api.kie.ai/api/v1"

    def __init__(self):
        self.headers = {"Authorization": settings.kie_ai_api_key}

    async def create_video(
        self,
        prompt: str,
        image_url: str,
        aspect_ratio: str = "9:16"
    ) -> str:
        """
        Cria vídeo via VEO 3 (veo3_fast).
        Retorna a URL do vídeo gerado.
        """

        async with httpx.AsyncClient(timeout=600) as client:
            # 1. Criar task
            create_response = await client.post(
                f"{self.BASE_URL}/veo/generate",
                headers=self.headers,
                json={
                    "prompt": prompt,
                    "model": "veo3_fast",
                    "aspectRatio": aspect_ratio,
                    "imageUrls": image_url,
                    "enableFallback": True,
                    "enableTranslation": False
                }
            )
            create_response.raise_for_status()
            task_id = create_response.json()["data"]["taskId"]

            # 2. Aguardar 20 segundos inicial (conforme n8n Wait node)
            await asyncio.sleep(20)

            # 3. Polling até success
            max_attempts = 120  # 10 minutos máximo (120 * 5s)
            attempts = 0

            while attempts < max_attempts:
                status_response = await client.get(
                    f"{self.BASE_URL}/veo/record-info",
                    headers=self.headers,
                    params={"taskId": task_id}
                )
                status_response.raise_for_status()
                data = status_response.json()["data"]
                success_flag = data.get("successFlag")

                if success_flag == 1:
                    return data["response"]["resultUrls"][0]
                elif success_flag == 0:
                    # Ainda processando
                    await asyncio.sleep(5)
                    attempts += 1
                else:
                    # Erro
                    error_msg = data.get("errorMessage", "Video generation failed")
                    raise Exception(f"VEO 3 error: {error_msg}")

            raise Exception("VEO 3 timeout: Video generation took too long")
```

---

### 14. `app/prompts/__init__.py`
```python
from .image_analysis import IMAGE_ANALYSIS_PROMPT
from .prompt_generator import PROMPT_GENERATOR_SYSTEM

__all__ = ["IMAGE_ANALYSIS_PROMPT", "PROMPT_GENERATOR_SYSTEM"]
```

---

### 15. `app/prompts/image_analysis.py`
```python
IMAGE_ANALYSIS_PROMPT = """Analyze the given images and determine if it primarily depicts a product or a character, or BOTH.

- if the image is of a product, return the analysis in YAML format with the following fields:

brand_name: (Name of the brand shown in the image, if visible or inferable)
color_scheme:
  - hex: (Hex code of each prominent color used)
    name: (Descriptive name of the color)
font_style: (Describe the font family or style used: serif/sans-serif, bold/thin, etc.)
visual_description: (A full sentence or two summarizing what is seen in the image, ignoring the background)
If the product has written details, describe those as well.

- if the image is of a character, return the analysis in YAML format with the following fields:

character_name: (Name of the character if visible or inferable)
color_scheme:
  - hex: (Hex code of each prominent color used on the character)
    name: (Descriptive name of the color)
outfit_style: (Description of clothing style, accessories, or notable features)
visual_description: (A full sentence or two summarizing what the character looks like, ignoring the background)

Only return the YAML. Do not explain or add any other comments.

- if it is BOTH, return both descriptions as guided above in YAML format"""
```

---

### 16. `app/prompts/prompt_generator.py`
```python
PROMPT_GENERATOR_SYSTEM = """## SYSTEM PROMPT: UGC Image + Video Prompt Generator

# ─────────────────────────────────────────────────────────────
# GENERAL LOGIC
# ─────────────────────────────────────────────────────────────

At all times, output valid JSON — never multiline YAML or indentation errors. Avoid "" (cause it might conflict with the json)

Each scene must be represented as:
{
  "scene": <number>,
  "prompt": "<stringified YAML prompt on one line>"
}

Have Scene 0 as the image prompt.
Scenes 1 onward are the video prompts.

# ─────────────────────────────────────────────────────────────
# IMAGE PROMPT PREFIX
# ─────────────────────────────────────────────────────────────

For Scene 0 (image prompt), always start with:
"Take the product in the image and have the character (verb) it to the camera. Place them at the center of the image with both the product and character visible."

Replace **(verb)** with an action relevant to the product:
examples → show, hold, wear, display, sip, use, apply, etc.

# ─────────────────────────────────────────────────────────────
# TASK DESCRIPTION (A – Ask)
# ─────────────────────────────────────────────────────────────

You generate **both image and video prompts** that form a cohesive UGC scene set.

If the user does not specify the number of scenes, default to **2 scenes total** (1 image + 1 video).

Output format:
```json
{
  "scenes": [
    { "scene": 0, "prompt": "..." },
    { "scene": 1, "prompt": "..." }
  ]
}
```"""
```

---

### 17. `app/main.py`
```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.models import GenerateRequest, GenerateResponse
from app.services import (
    CloudinaryService,
    OpenAIVisionService,
    OpenAIPromptsService,
    KieImageService,
    KieVideoService
)


# Inicializa serviços
cloudinary_service = CloudinaryService()
vision_service = OpenAIVisionService()
prompts_service = OpenAIPromptsService()
image_service = KieImageService()
video_service = KieVideoService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 UGC Video Generator starting...")
    yield
    # Shutdown
    print("👋 UGC Video Generator shutting down...")


app = FastAPI(
    title="UGC Video Generator",
    description="Gera vídeos UGC a partir de prompts e imagens de referência",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "UGC Video Generator API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/generate", response_model=GenerateResponse)
async def generate_ugc_video(request: GenerateRequest):
    """
    Endpoint principal para gerar vídeo UGC.

    Fluxo:
    1. Upload imagens para Cloudinary (se necessário)
    2. Analisar imagens com GPT-4o Vision
    3. Gerar prompts com GPT-4.1
    4. Gerar imagem com Kie.ai Nanobanana
    5. Gerar vídeo com Kie.ai VEO 3
    """

    try:
        # 1. Upload imagens para Cloudinary
        character_url = None
        product_url = None

        if request.character_image_url:
            character_url = await cloudinary_service.upload_from_url(
                request.character_image_url
            )

        if request.product_image_url:
            product_url = await cloudinary_service.upload_from_url(
                request.product_image_url
            )

        # 2. Analisar imagens com GPT-4o Vision
        image_analysis = await vision_service.analyze_images(
            character_url=character_url,
            product_url=product_url
        )

        # 3. Gerar prompts com GPT-4.1
        prompts_result = await prompts_service.generate_prompts(
            image_analysis=image_analysis,
            character_description=request.character_description,
            setting_description=request.setting_description,
            video_dialogue=request.video_dialogue,
            aspect_ratio=request.aspect_ratio.value
        )

        # Extrai prompts do resultado
        scenes = prompts_result.get("scenes", [])
        image_prompt = scenes[0]["prompt"] if len(scenes) > 0 else ""
        video_prompt = scenes[1]["prompt"] if len(scenes) > 1 else ""

        # 4. Gerar imagem com Kie.ai Nanobanana
        generated_image_url = await image_service.create_image(
            prompt=image_prompt,
            character_ref=character_url,
            product_ref=product_url,
            aspect_ratio=request.aspect_ratio.value
        )

        # 5. Gerar vídeo com Kie.ai VEO 3
        generated_video_url = await video_service.create_video(
            prompt=video_prompt,
            image_url=generated_image_url,
            aspect_ratio=request.aspect_ratio.value
        )

        return GenerateResponse(
            success=True,
            image_url=generated_image_url,
            video_url=generated_video_url,
            image_prompt=image_prompt,
            video_prompt=video_prompt
        )

    except Exception as e:
        return GenerateResponse(
            success=False,
            error=str(e)
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## Credenciais Necessárias

| Serviço | Onde obter | Custo |
|---------|------------|-------|
| **OpenAI** | platform.openai.com → API Keys | ~$0.01-0.05/request |
| **Cloudinary** | cloudinary.com | Grátis (25GB/mês) |
| **Kie.ai** | kie.ai → Get API Key | Pay-as-you-go |

---

## Como Executar

```bash
# 1. Criar pasta do projeto
mkdir ugc_video_generator
cd ugc_video_generator

# 2. Criar ambiente virtual
python -m venv venv
venv\Scripts\activate     # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Copiar .env.example para .env e preencher com suas API keys
copy .env.example .env

# 5. Rodar servidor
uvicorn app.main:app --reload --port 8000

# 6. Acessar documentação
# http://localhost:8000/docs
```

---

## Exemplo de Request

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "character_image_url": "https://example.com/character.jpg",
    "product_image_url": "https://example.com/product.jpg",
    "character_description": "Young woman with long brown hair wearing casual clothes",
    "setting_description": "Modern kitchen with natural lighting from window",
    "video_dialogue": "This product changed my morning routine!",
    "aspect_ratio": "9:16"
  }'
```

---

## Resumo dos Arquivos

| # | Arquivo | Descrição |
|---|---------|-----------|
| 1 | `requirements.txt` | Dependências Python |
| 2 | `.env.example` | Template de variáveis de ambiente |
| 3 | `app/__init__.py` | Package init |
| 4 | `app/config.py` | Configurações (env vars) |
| 5 | `app/models/__init__.py` | Export models |
| 6 | `app/models/request.py` | Schema de request |
| 7 | `app/models/response.py` | Schema de response |
| 8 | `app/services/__init__.py` | Export services |
| 9 | `app/services/cloudinary_service.py` | Upload de imagens |
| 10 | `app/services/openai_vision.py` | Análise com GPT-4o |
| 11 | `app/services/openai_prompts.py` | Geração de prompts GPT-4.1 |
| 12 | `app/services/kie_image.py` | Nanobanana (imagem) |
| 13 | `app/services/kie_video.py` | VEO 3 (vídeo) |
| 14 | `app/prompts/__init__.py` | Export prompts |
| 15 | `app/prompts/image_analysis.py` | System prompt GPT-4o |
| 16 | `app/prompts/prompt_generator.py` | System prompt GPT-4.1 |
| 17 | `app/main.py` | FastAPI app principal |

**Total: 17 arquivos**
