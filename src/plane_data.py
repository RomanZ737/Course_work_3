import logging
import os

# Путь к папке с лог-файлами
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")

# Путь к папке с файлами данных
DATA_FILE_PATH = os.path.join(os.path.dirname(__file__), "../data/")


logger = logging.getLogger("plane_data")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "plane_data.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


class PlaneInfo:

    planes_array: list["PlaneInfo"] = []  # Список словарей со всеми самолётами
    call_sign_count: int = 0
    call_sign_list: list = []

    __slots__ = ("callsign", "country", "longitude", "latitude", "baro_alt", "is_on_ground", "airspeed")

    def __init__(
        self,
        callsign: str,
        country: str,
        longitude: float,
        latitude: float,
        baro_alt: float,
        is_on_ground: bool,
        airspeed: float,
    ):

        self.callsign = callsign
        self.country = country
        self.longitude = longitude
        self.latitude = latitude
        self.baro_alt = baro_alt
        self.is_on_ground = is_on_ground
        self.airspeed = airspeed

        self.__validate_callsign(callsign)
        self.__validate_country(country)
        self.__validate_longitude(longitude)
        self.__validate_latitude(latitude)
        self.__validate_baro_alt(baro_alt)
        self.__validate_is_on_ground(is_on_ground)
        self.__validate_airspeed(airspeed)

    def __validate_callsign(self, callsign: str) -> None:
        """Валидация позывного ВС"""
        self.callsign = callsign.replace(" ", "")
        if (
            callsign is None
            or callsign == ""
            or type(callsign) is not str
            or str(callsign).upper() in PlaneInfo.call_sign_list
        ):
            self.callsign = str(callsign) + "CALLSIGN" + str(PlaneInfo.call_sign_count)

        PlaneInfo.call_sign_count += 1
        PlaneInfo.call_sign_list.append(str(callsign).upper())

    def __validate_country(self, country: str) -> None:
        """Валидация страны ВС"""
        if country is None or country == "" or type(country) is not str:
            self.country = "Нет данных"

    def __validate_longitude(self, longitude: float) -> None:
        """Валидация долготы ВС"""
        if longitude is None or longitude == "" or type(longitude) is not float:
            self.longitude = 0.0

    def __validate_latitude(self, latitude: float) -> None:
        """Валидация широты ВС"""
        if latitude is None or latitude == "" or type(latitude) is not float:
            self.latitude = 0.0

    def __validate_baro_alt(self, baro_alt: float) -> None:
        """Валидация барометрической высоты ВС"""
        if baro_alt is None or baro_alt == "" or type(baro_alt) is not float:
            self.baro_alt = 0.0

    def __validate_is_on_ground(self, is_on_ground: bool) -> None:
        """Валидация признака нахождения ВС на земле"""
        if is_on_ground is None or is_on_ground == "" or type(is_on_ground) is not bool:
            self.is_on_ground = True

    def __validate_airspeed(self, airspeed: float) -> None:
        """Валидация воздушной скорости ВС"""
        if airspeed is None or airspeed == "" or type(airspeed) is not float:
            self.airspeed = 0.0

    @staticmethod
    def new_plane(plane_data: list) -> "PlaneInfo":
        """
        Метод служит для создания объекта класса из внешних данных (API)
        """
        callsign = plane_data[1]
        country = plane_data[2]
        longitude = plane_data[5]
        latitude = plane_data[6]
        baro_alt = plane_data[7]
        is_on_ground = plane_data[8]
        airspeed = plane_data[9]
        return PlaneInfo(callsign, country, longitude, latitude, baro_alt, is_on_ground, airspeed)

    def __str__(self) -> str:
        return (
            f"{'----'*10}\n"
            f"Позывной: {self.callsign}\n"
            f"Страна Регистрации: {self.country}\n"
            f"Высота: {round(self.baro_alt * 3.28084)} ft.\n"
            f"Скорость: {round(self.airspeed * 1.94384)} kt.\n"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PlaneInfo):
            raise TypeError("Нельзя сравнивать объекты разных классов")
        if self.baro_alt == other.baro_alt:
            return True
        else:
            return False

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, PlaneInfo):
            raise TypeError("Нельзя сравнивать объекты разных классов")
        if self.baro_alt > other.baro_alt:
            return True
        else:
            return False

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, PlaneInfo):
            raise TypeError("Нельзя сравнивать объекты разных классов")
        if self.baro_alt < other.baro_alt:
            return True
        else:
            return False

    @classmethod
    def add_planes(cls, planes_dict: dict) -> list["PlaneInfo"]:
        """
        Метод формирует список объектов класса
        """
        for plane_data in planes_dict["states"]:
            PlaneInfo.planes_array.append(PlaneInfo.new_plane(plane_data))
        return PlaneInfo.planes_array
