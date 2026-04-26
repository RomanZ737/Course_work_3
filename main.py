from src.api_connect import APIAdapter
from src.db_interact import DBManager
from src.plane_data import PlaneInfo
from src.utils import plane_callsign_check


#Список стран для получения данных о самолётах
country_list = ['Russia', 'Canada', 'Japan', 'Germany']

def user_interaction():
    """
        Отвечает за основную логику программы.
        Связывает функциональности между собой и взаимодействует с пользователем.
        """
    print("Привет! Добро пожаловать в программу работы с полётными даннами")
    print('Обновляю данные, один момент....')

    api = APIAdapter()
    db_manager = DBManager()

    for country in country_list:  # Запрашиваем список самолётов через API и загружаем их в БД
        planes_json = api.get_planes(country)
        aeroplanes = PlaneInfo.add_planes(planes_json)
        check_planes = plane_callsign_check(aeroplanes)
        db_manager.add_data_to_db(country, check_planes)
        print()
        print("Обновились данные по стране: ", country)
    print()
    print('Данные обновлены')
    print()
    print("Выберите пункт: ")
    while True:
        print("1. Получить список стран и количество самолётов")
        print("2. получить список всех воздушных судов")
        print("3. Получить среднюю скорость по самолётам")
        print("4. Получить список всех самолётов, у которых скорость выше средней")
        print("5. Получить список самолётов по ключевому слову в позывном")
        print("6. Выйти из программы")
        choice = input("Пользователь: ")
        if choice == "1":
            print()
            db_manager.get_countries_and_aeroplanes_count()
            print()
        elif choice == "2":
            print()
            db_manager.get_all_aeroplanes()
            print()

        elif choice == "3":
            print()
            db_manager.get_avg_speed()
            print()

        elif choice == "4":
            print()
            db_manager.get_aeroplanes_with_higher_speed()
            print()

        elif choice == "5":
            keyword = input('Введите слово: ')
            print()
            db_manager.get_aeroplanes_with_keyword(keyword)
            print()

        elif choice == "6":
            break
        else:
            print("Вы не выбрали действие")

if __name__ == '__main__':
    user_interaction()



