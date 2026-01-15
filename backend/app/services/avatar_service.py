import json
import random
from pathlib import Path
from typing import List, Optional

from app.schemas.avatar import Avatar
from app.schemas.niche import Niche, Setting, Tone


class AvatarService:
    """Servico para gerenciamento de avatares e nichos."""

    def __init__(self):
        self._avatars: List[Avatar] = []
        self._niches: List[Niche] = []
        self._settings: List[Setting] = []
        self._tones: List[Tone] = []
        self._load_data()

    def _load_data(self):
        """Carrega dados dos arquivos JSON."""
        data_dir = Path(__file__).parent.parent / "data"

        # Carrega avatares
        avatars_file = data_dir / "avatars.json"
        if avatars_file.exists():
            with open(avatars_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._avatars = [Avatar(**a) for a in data.get("avatars", [])]

        # Carrega nichos
        niches_file = data_dir / "niches.json"
        if niches_file.exists():
            with open(niches_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._niches = [Niche(**n) for n in data.get("niches", [])]
                self._settings = [Setting(**s) for s in data.get("settings", [])]
                self._tones = [Tone(**t) for t in data.get("tones", [])]

    def get_all_avatars(self) -> List[Avatar]:
        """Retorna todos os avatares."""
        return self._avatars

    def get_avatar_by_id(self, avatar_id: str) -> Optional[Avatar]:
        """Retorna um avatar pelo ID."""
        for avatar in self._avatars:
            if avatar.id == avatar_id:
                return avatar
        return None

    def get_avatars_by_niche(self, niche: str) -> List[Avatar]:
        """Retorna avatares que suportam um nicho especifico."""
        return [a for a in self._avatars if niche in a.niches]

    def select_avatar_for_niche(self, niche: str) -> Optional[Avatar]:
        """
        Seleciona um avatar aleatorio para um nicho.
        Usado no modo ultra-minimo.
        """
        avatars = self.get_avatars_by_niche(niche)
        if not avatars:
            # Fallback: retorna qualquer avatar
            avatars = self._avatars
        return random.choice(avatars) if avatars else None

    def get_all_niches(self) -> List[Niche]:
        """Retorna todos os nichos."""
        return self._niches

    def get_niche_by_id(self, niche_id: str) -> Optional[Niche]:
        """Retorna um nicho pelo ID."""
        for niche in self._niches:
            if niche.id == niche_id:
                return niche
        return None

    def get_all_settings(self) -> List[Setting]:
        """Retorna todos os cenarios."""
        return self._settings

    def get_all_tones(self) -> List[Tone]:
        """Retorna todos os tons."""
        return self._tones

    def get_default_dialogue(self, niche_id: str) -> str:
        """Retorna um dialogo de exemplo para o nicho."""
        niche = self.get_niche_by_id(niche_id)
        if niche and niche.example_dialogues:
            return random.choice(niche.example_dialogues)
        return "Check out this amazing product!"

    def get_default_setting(self, niche_id: str, avatar: Avatar = None) -> str:
        """Retorna um cenario padrao para o nicho/avatar."""
        niche = self.get_niche_by_id(niche_id)

        # Se tem avatar, usa a afinidade dele
        if avatar and avatar.settings_affinity:
            # Interseccao com settings do nicho
            if niche:
                common = set(avatar.settings_affinity) & set(niche.default_settings)
                if common:
                    return random.choice(list(common))
            return random.choice(avatar.settings_affinity)

        # Usa setting do nicho
        if niche and niche.default_settings:
            return random.choice(niche.default_settings)

        return "sala"

    def get_default_tone(self, niche_id: str, avatar: Avatar = None) -> str:
        """Retorna um tom padrao para o nicho/avatar."""
        # Prioriza tom do avatar
        if avatar:
            return avatar.default_tone

        niche = self.get_niche_by_id(niche_id)
        if niche:
            return niche.default_tone

        return "casual"


# Singleton
avatar_service = AvatarService()
