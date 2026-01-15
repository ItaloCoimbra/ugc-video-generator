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
        Analisa imagens com GPT-4o Vision e retorna descricao em YAML.
        """
        # Monta lista de imagens disponiveis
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

        # Se nao tem imagens, retorna vazio
        if not image_contents:
            return ""

        # Monta o conteudo da mensagem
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
