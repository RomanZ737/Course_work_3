from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseAPIClass(ABC):
    """
    Абстрактный класс для api взаимодействия
    """

    @abstractmethod
    def get_planes(self, country: str) -> Optional[Dict[str, Any]]:
        pass
