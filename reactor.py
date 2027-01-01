from flask import (
    Blueprint, redirect, render_template, request, abort
)
from data import db_session
from data.user import User
from data.reactor import Reactor
from flask_login import current_user

import json
from data.achievement import new_ach, Achievement, ach_text

rs = Blueprint('simylator', __name__, url_prefix='/b')
s = [
    [0, 0, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 1, 2, 3, 2, 1, 1, 0],
    [1, 1, 5, 1, 5, 1, 5, 1, 1],
    [1, 2, 1, 3, 4, 3, 1, 2, 1],
    [1, 3, 5, 4, 1, 4, 5, 3, 1],
    [1, 2, 1, 3, 4, 3, 1, 2, 1],
    [1, 1, 5, 1, 5, 1, 5, 1, 1],
    [0, 1, 1, 2, 3, 2, 1, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 0, 0]]


@rs.route("/<id_re>")
def bsm(id_re):
    db_sess = db_session.create_session()
    try:
        if current_user.is_authenticated:
            achievement = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
            achievement = [_[0] for _ in achievement]
        else:
            achievement = []
        r = int(id_re)
        room = db_sess.query(Reactor).filter(Reactor.id == r).first()
        if room is None:
            db_sess.close()
            return abort(404)
        room: Reactor
        if room.private and (not current_user.is_authenticated or (current_user.id != room.main_player)):
            db_sess.close()
            return render_template("check_private.html", title="Блочный щит управления",
                                   description="Приватный Блочный щит управления РБМК-1000", id_re=id_re,
                                   achievement=achievement)
        type_game = room.mode
    except ValueError:
        r = id_re
        type_game = 0
        if id_re == "teach":
            type_game = 2
    db_sess.close()
    return render_template("BSM.html", s=s, id_reactor=r, copy=False, type_game=type_game,
                           title="Блочный щит управления", description="Блочный щит управления РБМК-1000",
                           achievement=achievement)


def get_game(id_room):
    db_sess = db_session.create_session()
    reactor = db_sess.query(Reactor).filter(Reactor.id == int(id_room)).first()
    if current_user.is_authenticated and reactor.main_player == current_user.id:
        reactor.activiti = True
        db_sess.commit()
    data = reactor.data_json
    db_sess.close()
    return json.loads(data)


@rs.route("/load_game/<id_room>")
def load_game(id_room):
    data = get_game(id_room)
    return {
        "game": data,
        "ach": ach_text,
    }


@rs.route("/send_ach", methods=["POST"])
def send_ach():
    if current_user.is_authenticated:
        data = request.get_json()
        db_sess = db_session.create_session()
        last = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
        user = db_sess.get(User, current_user.id)
        last = [_[0] for _ in last]
        if not (data["numer"] in last):
            ach = new_ach(current_user.id, data["numer"])
            user.points += ach.points
            db_sess.add(ach)
            db_sess.commit()
        db_sess.close()
    return {"log": 200}


@rs.route("/user/<id_re>")
def bsm_user(id_re):
    db_sess = db_session.create_session()
    if current_user.is_authenticated:
        achievement = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
        achievement = [_[0] for _ in achievement]
    else:
        achievement = []
    try:
        r = int(id_re)
        room = db_sess.query(Reactor).filter(Reactor.id == r).first()
        if room.private and (not current_user.is_authenticated or (current_user.id != room.main_player)):
            db_sess.close()
            return render_template("check_private.html", title="Блочный щит управления",
                                   description="Приватный Блочный щит управления РБМК-1000", id_re=id_re,
                                   achievement=achievement)
    except ValueError:
        pass
    db_sess.close()
    return render_template("BSM.html", s=s, id_reactor=int(id_re), copy=True,
                           title="Блочный щит управления", description="Блочный щит управления РБМК-1000",
                           achievement=achievement)


@rs.route("/private/main/<id_re>", methods=["POST"])
def bsm_private(id_re):
    db_sess = db_session.create_session()
    if current_user.is_authenticated:
        achievement = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
        achievement = [_[0] for _ in achievement]
    else:
        achievement = []
    try:
        r = int(id_re)
        room = db_sess.query(Reactor).filter(Reactor.id == r).first()
        if room is None:
            db_sess.close()
            return abort(404)
        room: Reactor
        copy = False
        if room.cnt_player != 0:
            copy = True
        if room.check_password(request.form["password"]):
            type_game = room.mode
            db_sess.close()
            return render_template("BSM.html", s=s, id_reactor=r, copy=copy, type_game=type_game,
                                   title="Блочный щит управления", description="Блочный щит управления РБМК-1000",
                                   achievement=achievement)
        db_sess.close()
        return render_template("check_private.html", title="Блочный щит управления",
                               description="Приватный Блочный щит управления РБМК-1000", id_re=id_re,
                               achievement=achievement)

    except ValueError:
        db_sess.close()
        return abort(404)


@rs.route("/get_data_start/<condition>")
def get_data_task(condition):
    try:
        file = open(f'db/{condition}.json', mode="r")
        data_json = file.read()
        file.close()
        return json.loads(data_json)
    except FileNotFoundError:
        return {"log": "error"}
