import os

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

from src.plane_data import PlaneInfo
from src.utils import country_and_planes_data_tuple_list, planes_to_tuple_list

# Загрузка переменных из .env-файла
load_dotenv()
tables = ["planes", "countries"]


class DBManager:
    """
    Класс для взаимодействия с базой данных
    """

    def __init__(self) -> None:
        self.conn_params = {
            "host": os.getenv("HOST"),
            "port": os.getenv("PORT"),
            "database": os.getenv("DATA_BASE"),
            "user": os.getenv("USER"),
            "password": os.getenv("PASSWORD"),
        }
        self.tables = tables
        self.__db_init()

    def get_countries_and_aeroplanes_count(self) -> None:
        """получает список всех стран и количество самолетов в их воздушных пространствах"""
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = """SELECT country, COUNT(*) FROM countries
                                    GROUP BY country ORDER BY COUNT(*) DESC"""
                cursor.execute(query_for_planes)
                results = cursor.fetchall()
                for country, count in results:
                    print(f"{country}: {count} самолётов(а)")

    def get_all_aeroplanes(self) -> None:
        """получает список всех воздушных судов"""
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = """SELECT callsign, country, baro_alt FROM planes ORDER BY country"""
                cursor.execute(query_for_planes)
                results = cursor.fetchall()
                for callsign, country, baro_alt in results:
                    print(f"Позывной: {callsign}, Страна: {country}, Высота полёта: {baro_alt} футов")

    def get_avg_speed(self) -> None:
        """получает среднюю скорость по самолетам"""
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = """SELECT AVG(airspeed) FROM planes"""
                cursor.execute(query_for_planes)
                results = cursor.fetchall()
                avg_airspeed = results[0][0]
                print(f"Средняя скорость: {round(avg_airspeed)} узлов")

    def get_aeroplanes_with_higher_speed(self) -> None:
        """получает список всех самолетов, у которых скорость выше средней"""
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = """SELECT callsign, country, airspeed
                                      FROM planes WHERE airspeed > (SELECT AVG(airspeed) FROM planes)"""
                cursor.execute(query_for_planes)
                results = cursor.fetchall()
                for callsign, country, airspeed in results:
                    print(f"Позывной: {callsign}, Страна: {country}, Скорость полёта: {airspeed} узлов")

    def get_aeroplanes_with_keyword(self, keyword: str) -> None:
        """получает список всех самолетов, в позывном которых содержатся переданные в метод символы"""
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = f"SELECT callsign, country, airspeed FROM planes WHERE callsign LIKE '%{keyword}%'"
                cursor.execute(query_for_planes)
                results = cursor.fetchall()
                if results:
                    for callsign, country, airspeed in results:
                        print(f"Позывной: {callsign}, Страна: {country}, Скорость полёта: {airspeed} узлов")
                else:
                    print(f"Самолёты с ключевым словом '{keyword}' в позывном отсутствуют")

    def __db_init(self) -> None:
        """Проверяет существование таблиц, если таблицы существуют, то очищает их, если нет - создаёт заново"""

        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                for table_name in tables:
                    cursor.execute(
                        f"SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = '{table_name}')"
                    )
                    if cursor.fetchone()[0]:  # очищаем таблицу, если она существует
                        cursor.execute(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE")
                        conn.commit()
                    else:  # Создаём таблицу, если она не существует
                        if table_name == "planes":
                            cursor.execute(
                                            "CREATE TABLE planes ("
                                            "callsign varchar (200) PRIMARY KEY, "
                                            "country varchar (200) NOT NULL, "
                                            "longitude decimal, "
                                            "latitude decimal, "
                                            "baro_alt decimal, "
                                            "is_on_ground boolean, "
                                            "airspeed decimal"
                                            ")"
                            )
                            conn.commit()
                        elif table_name == "countries":
                            cursor.execute(
                                            "CREATE TABLE countries ("
                                            "country varchar (200) NOT NULL, "
                                            "callsign varchar (200), "
                                            "CONSTRAINT fk_callsign_planes FOREIGN KEY "
                                            "(callsign) REFERENCES planes(callsign))"
                            )
                            conn.commit()

    def add_data_to_db(self, country: str, planes_data: list['PlaneInfo']) -> None:
        """Добавляем данные в БД странам и самолётам"""
        planes_table_data_to_add = planes_to_tuple_list(planes_data)
        with psycopg2.connect(**self.conn_params) as conn:
            with conn.cursor() as cursor:
                query_for_planes = """INSERT INTO planes (  callsign,
                                                            country,
                                                            longitude,
                                                            latitude,
                                                            baro_alt,
                                                            is_on_ground,
                                                            airspeed) VALUES %s"""
                execute_values(cursor, query_for_planes, planes_table_data_to_add)
                conn.commit()
                country_table_data_to_add = country_and_planes_data_tuple_list(country, planes_data)
                query_for_countries = """INSERT INTO countries (country, callsign) VALUES %s"""
                execute_values(cursor, query_for_countries, country_table_data_to_add)
