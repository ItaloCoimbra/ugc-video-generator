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

        # Se ja e uma URL do Cloudinary, retorna direto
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
