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


def new_ach(id_user, numer):
    alert = Achievement()
    alert.id_user = id_user
    alert.type = numer
    if numer == 1:
        alert.img = ""
        alert.points = 10
    elif numer == 3:
        alert.img = ""
        alert.points = 80
    return alert


ach_text = {
    1: "Вывод на МКУ",
    3: "3200",

}