import logging
import os

from src.plane_data import PlaneInfo

LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")
logger = logging.getLogger("utils")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "utils.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

callsign_list = []


def planes_to_tuple_list(planes_dict: list["PlaneInfo"]) -> list:
    """Функция преобразует список с объектами самолётов
    в список кортежей с данными самолётов для записи в базу данных"""
    planes_list = []
    for plane in planes_dict:
        planes_list.append(
            (
                plane.callsign,
                plane.country,
                plane.longitude,
                plane.latitude,
                plane.baro_alt,
                plane.is_on_ground,
                plane.airspeed,
            )
        )
    return planes_list


def country_and_planes_data_tuple_list(country: str, planes_dict: list["PlaneInfo"]) -> list:
    """Функция преобразует список объектов и страну в список картежей с позывным самолёта
    и страной, в которой он находится"""
    planes_and_country_list = []
    for plane in planes_dict:
        planes_and_country_list.append((country, plane.callsign))
    return planes_and_country_list


def plane_callsign_check(planes_dict: list["PlaneInfo"]) -> list["PlaneInfo"]:
    """Проверяет уникальность позывного самолёта"""
    new_plane_objects_dict = []
    for plane in planes_dict:
        if plane.callsign not in callsign_list:
            new_plane_objects_dict.append(plane)
        callsign_list.append(plane.callsign)
    return new_plane_objects_dict
