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
        Gera prompts para imagem e video usando GPT-4.1.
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
