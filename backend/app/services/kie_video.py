import httpx
import asyncio
from app.config import settings


class KieVideoService:
    """
    Servico para geracao de videos via Kie.ai VEO 3.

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
        Cria video via VEO 3 (veo3_fast).
        Retorna a URL do video gerado.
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

            # 2. Aguardar 20 segundos inicial
            await asyncio.sleep(20)

            # 3. Polling ate success
            max_attempts = 120  # 10 minutos maximo (120 * 5s)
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
