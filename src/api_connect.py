import logging
import os
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv

from src.abs_classes import BaseAPIClass

# Загрузка переменных из .env-файла
load_dotenv()

# Путь к папке с лог-файлами
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")

# Путь к папке с файлами данных
DATA_FILE_PATH = os.path.join(os.path.dirname(__file__), "../data/")

logger = logging.getLogger("api_connect")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "api_connect.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


class APIAdapter(BaseAPIClass):
    """
    Класс для запроса к API
    """

    def __init__(self) -> None:
        self.__openstreetmap_url = os.getenv("OPENSTREETMAP_URL")
        self.__opensky_url = os.getenv("OPENSKY_URL")
        self.__aeroplanes: Optional[Dict[str, Any]] = None
        self.__coordinates: Optional[Dict[str, Any]] = None

    def get_planes(self, country: str) -> Optional[Dict[str, Any]]:
        """
        Метод, с помощью которого делается основной запрос данных
        """
        self.__get_coordinates(country)
        self.__get_aeroplanes_data(self.__coordinates)
        return self.__aeroplanes

    def __get_coordinates(self, country: str) -> None:
        """
        Метод служит для получения координат заданной страны
        """
        canada_coordinates = {
            "lamin": "41.6765597",
            "lamax": "83.3362128",
            "lomin": "-141.0027500",
            "lomax": "-52.3237664",
        }
        headers_nominatim = {
            "User-Agent": "test-app",
        }

        params_nominatim = {
            "country": country,
            "format": "json",
            "limit": 1,
        }
        try:
            response = requests.get(url=self.__openstreetmap_url, params=params_nominatim, headers=headers_nominatim)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при запросе координат: {e}")
            print(
                f"Внимание! При запросе координат страны {country} возникла ошибка:\n{e}\n"
                f"Предоставлены стандартные координаты страны 'Canada'"
            )
            self.__coordinates = canada_coordinates
        except Exception as e:
            logger.error(f"Ошибка при запросе координат: {e}")
            # Если возникает ошибка, то по умолчанию присваиваются координаты для запроса Canada
            print(
                f"Внимание! При запросе координат страны {country} возникла ошибка:\n{e}\n"
                f"Предоставлены стандартные координаты страны 'Canada'"
            )
            self.__coordinates = canada_coordinates
        else:
            try:
                data = response.json()

                geo_coordinates = data[0].get("boundingbox")

                logger.info(f"Координаты для запроса '{country}' успешно получены")
            except IndexError as e:
                print("Выбранной вами страны не найдено, предоставлены координаты страны 'Canada'")
                logger.warning(f"Выбранной вами страны не найдено {e}")
                self.__coordinates = canada_coordinates

            else:
                # Параметры для фильтрации самолетов по их географическим координатам.
                self.__coordinates = {
                    "lamin": geo_coordinates[0],
                    "lamax": geo_coordinates[1],
                    "lomin": geo_coordinates[2],
                    "lomax": geo_coordinates[3],
                }

    def __get_aeroplanes_data(self, coordinates: Dict[str, str]) -> None:
        """
        Метод служит для получения информации о самолётах по заданным координатам района
        """
        try:
            response = requests.get(url=self.__opensky_url, params=coordinates)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при запросе самолётов: {e}")
            print(f"Внимание! При запросе информации по самолётам возникла ошибка:\n{e}")
            self.__aeroplanes = None
        except Exception as e:
            logger.error(f"Ошибка при запросе самолётов: {e}")
            print(f"Внимание! При запросе информации по самолётам возникла ошибка:\n{e}")
            self.__aeroplanes = None
        # Присваиваем ответ переменной класса
        else:
            logger.info("Информация по самолётам успешно получена")
            self.__aeroplanes = response.json()
