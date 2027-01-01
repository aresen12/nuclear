from flask import (
    Blueprint, redirect, render_template, request, abort
)
from data import db_session
from flask_login import current_user
from data.admin import Admin, permissions
from data.user import User
from data.alerts import new_alert, Alert
from data.actions import Action, new_action
from data.admin_voting import Voting
import datetime
from config import password_temporary
from data.reactor import Reactor
from data.achievement import Achievement, new_ach

panel = Blueprint('admin_panel', __name__, url_prefix='/panel')


@panel.route("/", methods=["GET", "POST"])
def main_page():
    if request.method == "GET":
        if current_user.is_authenticated:
            db_sess = db_session.create_session()
            if db_sess.query(Admin).filter(Admin.id_user == current_user.id).first() is None:
                db_sess.close()
                return {"log": "permission denied"}
            activiti = db_sess.query(Admin.name, Admin.time_activiti, Admin.permissions, Admin.id_user).all()
            users = db_sess.query(User).all()
            voting = db_sess.query(Voting).all()
            actions = db_sess.query(Action).all()
            rooms = db_sess.query(Reactor).all()
            db_sess.close()
            return render_template("/panel/admin_panel.html", votings=voting, activiti_list=activiti, user_list=users,
                                   actions=actions, permissions=permissions, block_pages=[], rooms=rooms)
        return {"log": "Not authenticated"}
    else:
        if not current_user.is_authenticated:
            return "permission denied"
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None:
            db_sess.close()
            return abort(405)
        admin.time_activiti = datetime.datetime.now()
        voting = Voting()
        voting.id_user = request.form["id_admin"]
        if request.form["text"].strip() != "":
            voting.text = request.form["text"]
        new_p = []
        for i in range(len(permissions)):
            if f"p{i + 1}" in request.form:
                new_p.append(str(i + 1))
        voting.permissions = " ".join(new_p)
        voting.cnt = len(db_sess.query(Admin).all()) - 2
        db_sess.add(voting)
        # alert = new_alert(request.form["text_alert"], current_user.id)
        # db_sess.add(alert)
        action = new_action(2, current_user.id)
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return redirect("/panel")


# permissions
# 1 - удаление пользователя
# 2 - блокировка пользователя
# 3 - отправка новостей
# 4 - блокировка разблокировка страниц
# 5 - установка временного пароля

@panel.route("/delete_user_by_id", methods=["POST"])
def delete_user():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("1" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        user = db_sess.query(User).filter(User.id == data["user_id"]).first()
        action = new_action(1, current_user.id, user_id=data["user_id"])
        db_sess.delete(user)
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}


@panel.route("/delete_reactor_by_id", methods=["POST"])
def delete_reactor():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("1" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        user = db_sess.query(Reactor).filter(Reactor.id == data["reactor_id"]).first()
        action = new_action(7, current_user.id, user_id=data["reactor_id"])
        db_sess.delete(user)
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}


@panel.route("/add_ach_user", methods=["POST"])
def add_ach_user():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None:
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        ach = new_ach(data["user_id"], data["numer"])
        action = new_action(7, current_user.id, user_id=data["user_id"])
        user = db_sess.get(User, data["user_id"])
        user.points += ach.points
        db_sess.add(action)
        db_sess.add(ach)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}


@panel.route("/clear_reactor_by_id", methods=["POST"])
def clear_reactor():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("1" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        rea = db_sess.query(Reactor).filter(Reactor.id == data["reactor_id"]).first()
        rea.cnt_player = 0
        action = new_action(8, current_user.id, user_id=data["reactor_id"])
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}


@panel.route("/set_password_user", methods=["POST"])
def set_password_user():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("5" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        user = db_sess.query(User).filter(User.id == data["user_id"]).first()
        action = new_action(9, current_user.id, user_id=data["user_id"])
        user.set_password(password_temporary)
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": f"Установлен временный пароль {password_temporary}"}
    return redirect("/login")


@panel.route("/block_user", methods=["POST"])
def block_user():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("2" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        user = db_sess.query(User).filter(User.id == data["user_id"]).first()
        action = new_action(5, current_user.id, user_id=data["user_id"])
        user.block = True
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}
    return redirect("/login")


@panel.route("/unblock_user", methods=["POST"])
def unblock_user():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("2" in admin.permissions.split()) or not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.time_activiti = datetime.datetime.now()
        user = db_sess.query(User).filter(User.id == data["user_id"]).first()
        action = new_action(6, current_user.id, user_id=data["user_id"])
        user.block = False
        db_sess.add(action)
        db_sess.commit()
        db_sess.close()
        return {"log": "Успешно"}
    return {"log": "not auth"}


@panel.route("/news", methods=["GET", "POST"])
def news():
    if request.method == "GET":
        if current_user.is_authenticated:
            db_sess = db_session.create_session()
            if db_sess.query(Admin).filter(Admin.id_user == current_user.id).first() is None:
                db_sess.close()
                return "permission denied"
            alerts = db_sess.query(Alert).all()
            db_sess.close()
            return render_template("/panel/news.html", news=alerts)
    else:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("3" in admin.permissions.split()):
            return abort(405)
        admin.time_activiti = datetime.datetime.now()
        alert = new_alert(request.form["text_alert"], current_user.id)
        action = new_action(2, current_user.id)
        db_sess.add(action)
        db_sess.add(alert)
        db_sess.commit()
        db_sess.close()
        return redirect("/")


@panel.route("/delete_news_by_id", methods=["POST"])
def delete_news():
    if current_user.is_authenticated:
        data = request.get_json()
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None or not ("3" in admin.permissions.split()):
            return abort(405)
        admin.time_activiti = datetime.datetime.now()
        news_ = db_sess.query(Alert).filter(Alert.id == data["id_news"]).first()
        db_sess.delete(news_)
        db_sess.commit()
        db_sess.close()
        return {"log": 200}
    return "s"


@panel.route("/profile")
def profile():
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        db_sess.close()
        return render_template("/panel/admin_profile.html", admin=admin)
    return {"log": "permi"}


@panel.route("/add_block_page", methods=["POST"])
def add_block_page():
    data = request.get_json()
    db_sess = db_session.create_session()
    admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
    if admin is None or not ("4" in admin.permissions.split()):
        db_sess.close()
        return abort(405)
    # block_pages.append(data["name_page"])
    return {"log": 200}


@panel.route("/delete_block_page", methods=["POST"])
def delete_block_page():
    data = request.get_json()
    db_sess = db_session.create_session()
    admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
    if admin is None or not ("4" in admin.permissions.split()):
        db_sess.close()
        return abort(405)
        # if data["name_page"] in block_pages:
        #     del block_pages[block_pages.index(data["name_page"])]
        return 200
    return abort(405)


@panel.route("/edit_prof", methods=["POST"])
def edit_prof():
    if current_user.id is None:
        return {"log": False}
    data = request.get_json()
    db_sess = db_session.create_session()
    user = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
    user.name = data["name"]
    user.time_activiti = datetime.datetime.now()
    db_sess.commit()
    db_sess.close()
    return {"log": True}


@panel.route("/edit_password", methods=["POST"])
def edit_password():
    if current_user.id is None:
        return {"log": False}
    data = request.get_json()
    db_sess = db_session.create_session()
    user = db_sess.query(Admin).filter(Admin.id == current_user.id).first()
    if user.check_password(data["old_password"]):
        user.set_password(data["new_password"])
        user.time_activiti = datetime.datetime.now()
        db_sess.commit()
    db_sess.close()
    return {"log": True}


@panel.route("/get_not_admin")
def get_no_admin_html():
    db_sess = db_session.create_session()
    users = db_sess.query(User).all()
    admins = db_sess.query(Admin.id_user).all()
    res = {"users": [{"id": user.id, "name": user.name, "username": user.email} for user in users
                      if not (user.id in admins)]
            }
    db_sess.close()
    return res


@panel.route("/add_new_admin", methods=["POST"])
def add_new_admin():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if not admin.check_password(data["password"]):
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        admin.activiti()
        admin_new = Admin()
        admin_new.name = data["name"]
        admin_new.id_user = data["id_user"]
        admin_new.set_password("CHANGE PASSWORD")
        db_sess.add(admin_new)
        db_sess.add(new_action(3, current_user.id))
        db_sess.commit()
        db_sess.close()
        return {"log": True}


@panel.route("/admin_voting", methods=["POST"])
def admin_voting():
    data = request.get_json()
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        admin = db_sess.query(Admin).filter(Admin.id_user == current_user.id).first()
        if admin is None:
            db_sess.close()
            return abort(400)
            # не помню коды точно bad req
        vote = db_sess.query(Voting).filter(Voting.id == data["voting_id"]).first()
        vote.voting(current_user.id, data["bool"])
        vote.check_vote(db_sess)
        db_sess.add(new_action(4, current_user.id))
        db_sess.commit()
        db_sess.close()
        admin.activiti()
    return {"log": True}
