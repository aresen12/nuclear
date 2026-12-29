import sqlalchemy
from flask_login import UserMixin
from data.db_session import SqlAlchemyBase
from sqlalchemy_serializer import SerializerMixin
import datetime


class Achievement(SqlAlchemyBase, UserMixin, SerializerMixin):
    __tablename__ = 'achievement'
    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    id_user = sqlalchemy.Column(sqlalchemy.Integer, nullable=True)
    points = sqlalchemy.Column(sqlalchemy.String, nullable=True, default=0)
    time = sqlalchemy.Column(sqlalchemy.String, default=datetime.datetime.now)
    img = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    type = sqlalchemy.Column(sqlalchemy.Integer, nullable=True)

    def get_date(self):
        date = str(self.time).split()[0].split("-")
        return f"{date[2]}.{date[1]}.{date[0]}"

    def __repr__(self):
        return f'{self.text}, {self.time}'


group = [{"title": "Обычные", "list": [9, 10, 11, 12, 13, 14, 15, 16, 17], "class": "usual"},
         {"title": "Необычные", "list": [1, 20, 21, 23, 24], "class": "unusual"},
         {"title": "Редкие", "list": [6, 3], "class": "rare"},
         ]


def new_ach(id_user, numer):
    alert = Achievement()
    alert.id_user = id_user
    alert.type = numer
    if numer == 1:
        alert.img = ""
        alert.points = 10
    elif numer in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17]:
        alert.points = 10
    elif numer in [6, 3]:
        alert.points = 50
    elif numer in [1, 20, 21, 23, 24]:
        alert.points = 25

    return alert


ach_text = {
    6: ["Проектная мощность", "впервые вывести реактор на 3200 МВт тепловой мощности в свободной игре", "17.svg"],
    1: ["Маленький атом", "впервые выполнить задание «Вывод на МКУ»", "16.svg"],
    3: ["Стабильность",
        "признак мастерства - удерживать мощность реактора на уровне 3200 МВт с отклонением не более 1% в течение 10 игровых минут",
        "35.svg"],
    9: ["Я у мамы ядерщик", "полностью пройти обучение и получить допуск к самостоятельной работе", "01.svg"],
    10: ["Со всеми бывает", "разрушить реактор во время обучения", "02.svg"],
    11: ["Первый нейтрон", "впервые достичь тепловой мощности реактора 1 МВт", "03.svg"],
    12: ["Да будет свет!", "выработать первые киловатты электроэнергии", "04.svg"],
    13: ["И кто это чинить будет?", "впервые вывести из строя турбогенератор", "06.svg"],
    14: ["Пронесло!", "дождаться автоматического срабатывания аварийной защиты", "07.svg"],
    15: ["Безопасность - наше всё", "наше всё - выполнить любое задание, ни разу не отключив автоматическую защиту",
         "08.svg"],
    16: ["Красная кнопка", "самостоятельно активировать АЗ-5", "09.svg"],
    17: ["Глаза и уши реактора", "впервые открыть СЦК «Скала»", "14.svg"],
    18: ["", ""],
    19: ["", ""],
    20: ["Обнинск, 1954", "сравняться с первой в мире АЭС, достигнув электрической мощности 5 МВт", "18.svg"],
    21: ["Электрификация", "получить не менее 500 МВт электрической мощности от одного турбогенератора", "19.svg"],
    22: ["Резерв наготове",
         "задействовать оба резервных дизель-генератора при выполнении задания (необычное, безопасность).", "20.svg"],
    23: ["Смена не задалась", "разрушить реактор, не продержавшись и минуты в свободной игре", "21.svg"],
    24: ["Бумажная работа", "впервые скопировать оперативный журнал СЦК «Скала»", "22.svg"],
    25: ["С новым атомом!", ""],
    26: ["День атомщика", ""],
    27: ["Первенец мирного атома", ""],
    28: ["Атомный проект", ""],
    29: ["День науки", ""],

}
