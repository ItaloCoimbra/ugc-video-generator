import httpx
import asyncio
import json
from app.config import settings


class KieImageService:
    """
    Servico para geracao de imagens via Kie.ai Nanobanana.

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

        # Monta lista de URLs de referencia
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

            # 2. Aguardar 20 segundos inicial
            await asyncio.sleep(20)

            # 3. Polling ate success
            max_attempts = 60  # 5 minutos maximo (60 * 5s)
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
