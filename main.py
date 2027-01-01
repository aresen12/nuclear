import datetime
import json
import math
import csv
from flask import Flask, request, render_template, redirect
from forms.login_form import LoginForm
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from data import db_session
from data.user import User, check_username
from data.reactor import Reactor
from data.achievement import Achievement, ach_text, group
from forms.register_form import RegisterForm
from forms.edit_form import EditForm
from reactor import rs
from wiki import wiki
from forum import forum
from events_io import socketio
from config import port, db_name, host, debug
from admin_panel import panel
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

application = Flask(__name__)
application.config['SECRET_KEY'] = 'certificate'
login_manager = LoginManager()
login_manager.init_app(application)
scheduler = BackgroundScheduler()
calendar_ach = []


def update_calender_ach():
    calendar_ach.clear()
    file = open("db/date_ach.csv")
    c_data = datetime.date.today()
    c_data = c_data.strftime("%d.%m")
    reader = csv.DictReader(file, delimiter=";")
    for row in reader:
        if row["date"] == c_data:
            calendar_ach.append(int(row["id"]))
    file.close()


scheduler.add_job(
    func=update_calender_ach,
    trigger=CronTrigger(hour=0, minute=0),
    id="daily_ach",
    replace_existing=True
)


@login_manager.user_loader
def load_user(user_id):
    db_sess = db_session.create_session()
    rs = db_sess.get(User, user_id)
    db_sess.close()
    return rs


@application.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect("/")


db_session.global_init(db_name)
application.register_blueprint(rs)
application.register_blueprint(wiki)
application.register_blueprint(forum)
application.register_blueprint(panel)
socketio.init_app(application)
update_calender_ach()
print(calendar_ach)


@application.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect("/")
    form = LoginForm()
    if form.validate_on_submit():
        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.email == form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data, duration=datetime.timedelta(hours=24 * 90))
            db_sess.close()
            return redirect("/")
        db_sess.close()
        return render_template('login.html',
                               message="Неправильный логин или пароль",
                               form=form,
                               description="Авторизация в симуляторе РБМК. Добро пожаловать оператор!")
    return render_template('login.html', title='Авторизация', form=form,
                           description="Авторизация в симуляторе РБМК. Добро пожаловать оператор!")


@application.route('/register', methods=['GET', 'POST'])
def reqister():
    form = RegisterForm()
    if form.validate_on_submit():
        if form.password.data != form.password_again.data:
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Пароли не совпадают", description='''Регистрация  в симуляторе РБМК.
Присоединяйся к команде. Управляй АЭС.''')
        db_sess = db_session.create_session()
        if db_sess.query(User).filter(User.email == form.email.data).first():
            db_sess.close()
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Такой пользователь уже есть", description='''Регистрация  в симуляторе РБМК.
Присоединяйся к команде. Управляй АЭС.''')
        user = User()
        user.name = form.name.data
        user.email = form.email.data
        user.set_password(form.password.data)
        db_sess.add(user)
        db_sess.commit()
        login_user(user, remember=True, duration=datetime.timedelta(hours=24 * 90))
        db_sess.close()
        return redirect('/b/teach')
    return render_template('register.html', title='Регистрация', form=form, description='''Регистрация  в симуляторе РБМК.
Присоединяйся к команде. Управляй АЭС.''')


@application.route('/my_ach', methods=['GET', 'POST'])
def my_ach():
    if current_user.is_authenticated:
        db_sess = db_session.create_session()
        items = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
        items = [_[0] for _ in items]
        db_sess.close()
        return render_template("my_ach.html", title="Мои достижения", items=items, text=ach_text, group=group)
    return redirect("/login")


@application.route('/profile', methods=['GET', 'POST'])
def profile():
    if request.method == "GET":
        if current_user.is_authenticated:
            try:
                level = math.log(current_user.points / 10, 2) + 1
            except ValueError:
                level = 0
            level = int(level)
            db_sess = db_session.create_session()
            items = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
            items = [_[0] for _ in items]
            db_sess.close()
            file = open("db/jobs.json")
            data = file.read()
            file.close()
            data = json.loads(data)
            return render_template("profile.html", items=items, text=ach_text, level=level,
                                   calendar_ach=calendar_ach, job=data[str(level)]
                                   )
        return redirect("/login")


@application.route('/edit/profile', methods=['GET', 'POST'])
def edit_prof():
    form = EditForm()
    if not form.validate_on_submit():
        if current_user.is_authenticated:
            form.email.data = current_user.email
            form.name.data = current_user.name
            return render_template('edit_prof.html', title='Регистрация', form=form, description='''Регистрация  в симуляторе РБМК.
            Присоединяйся к команде. Управляй АЭС.''')
        return redirect("/login")
    else:
        if current_user.id is None:
            return {"log": False}
        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.id == current_user.id).first()
        if user.email != form.email.data and (not check_username(db_sess=db_sess, username=form.email.data)):
            db_sess.close()
            return render_template('edit_prof.html', title='Регистрация', form=form,
                                   description='''Регистрация  в симуляторе РБМК.
                        Присоединяйся к команде. Управляй АЭС.''', message="Такой пользователь уже есть", )

        if form.password.data.strip() != "":
            if user.check_password(form.password.data):
                user.set_password(form.password_again.data)
            else:
                db_sess.close()
                return render_template('edit_prof.html', title='Регистрация', form=form,
                                       description='''Регистрация  в симуляторе РБМК.
            Присоединяйся к команде. Управляй АЭС.''', message="Неверный пароль", )
        user.email = form.email.data
        user.name = form.name.data
        db_sess.commit()
        db_sess.close()
        return redirect("/profile")


@application.route("/main", methods=["GET"])
@application.route("/", methods=["GET"])
def main():
    db_sess = db_session.create_session()
    users = db_sess.query(User).all()
    reactors = db_sess.query(Reactor).filter(Reactor.cnt_player != 0).all()
    reactors.sort(key=lambda r: r.cnt_player, reverse=True)
    users.sort(key=lambda user: user.points, reverse=True)
    if current_user.is_authenticated:
        my = db_sess.query(Reactor).filter(Reactor.main_player == current_user.id).all()
        for k in my:
            reactors.insert(0, k)
    db_sess.close()
    return render_template("main.html", title='симулятор ядерного реактора', users=users,
                           reactors=reactors,
                           description="Симулятор ядерного реактора. Управляй реактором в расширенном режиме.")


@application.route("/add_new_reactor", methods=["GET", "POST"])
def add_new_reactor():
    if request.method == "GET":
        if current_user.is_authenticated:
            return render_template("new_reactor.html", title="симулятор ядерного реактора",
                                   description="Создание нового реактора(БЩУ) в симуляторе РБМК-1000.")
        else:
            return redirect("/login")
    else:
        if current_user.is_authenticated:
            db_sess = db_session.create_session()
            reactor = Reactor()
            reactor.name = request.form["name"]
            if "private" in request.form:
                reactor.set_password(request.form["password"])
                reactor.private = True
            reactor.main_player = current_user.id
            file = open(f'db/{request.form["condition"]}.json', mode="r")
            reactor.data_json = file.read()
            file.close()
            reactor.mode = request.form["mode"]
            db_sess.add(reactor)
            db_sess.commit()
            db_sess.close()
            return redirect("/")
        else:
            return redirect("/login")


@application.route("/info/syz")
def info_syz():
    return render_template("syz_info.html", title="СУЗ РБМК-1000",
                           description="Игровая справка для оператора реактора симулятора РБМК-1000.")


@application.route("/win_game", methods=["POST"])
def win():
    data = request.get_json()
    file = open("db/task.json", mode="r")
    k = file.read()
    file.close()
    x = json.loads(k)
    db_sess = db_session.create_session()
    user = db_sess.query(User).filter(User.id == current_user.id).first()
    if not (user is None):
        user.points += x[str(data["id_task"])]["points"]
    db_sess.commit()
    db_sess.close()
    return {"log": 200}


@application.route("/info/turnover")
def info_turnover():
    return render_template("turnover_info.html", title="Турбина РБМК",
                           description="Игровая справка для оператора турбины симулятора РБМК-1000.")


@application.route("/reset_password")
def reset_password():
    return render_template("reset_password.html", title="Востановление пароля",
                           description="=Востановление пароля для симулятора РБМК-1000. rbmk-1000.ru")


@application.route("/delete/<room>", methods=["DELETE", "POST", "GET"])
def delete_room(room):
    db_sess = db_session.create_session()
    r = db_sess.query(Reactor).filter(Reactor.id == int(room)).first()
    if current_user.is_authenticated and r.main_player == current_user.id:
        db_sess.delete(r)
        db_sess.commit()
    db_sess.close()
    return redirect("/")


@application.route("/skala/<id_bsm>")
def skala(id_bsm):
    file = open("db/errors.json")
    errors = file.read()
    file.close()
    db_sess = db_session.create_session()
    if current_user.is_authenticated:
        achievement = db_sess.query(Achievement.type).filter(current_user.id == Achievement.id_user).all()
        achievement = [_[0] for _ in achievement]
    else:
        achievement = []
    db_sess.close()
    return render_template("skala.html", errors=errors, title="Скала", id_reactor=id_bsm,
                           description='Система центролизованного  контроля "Скала". Симулятор РБМК-1000.',
                           achievement=achievement)


@application.route("/save_game", methods=["POST"])
def save_to_db():
    data = request.get_json()
    db_sess = db_session.create_session()
    reactor = db_sess.query(Reactor).filter(Reactor.id == data["room"]).first()
    reactor.data_json = json.dumps(data)
    db_sess.commit()
    db_sess.close()
    return {"log": 200}


@application.route("/info/freeze")
def info_freeze():
    return render_template("freeze_info.html", title="Охлаждение реактора",
                           description="Игровая справка для оператора охлаждения(ВИУБ) симулятора РБМК-1000.")


@application.route("/info")
def info():
    return render_template("info.html", title="симулятор упралением ядерного реактора",
                           description="Игровая справка для симулятора РБМК-1000.")


@application.route("/robots.txt")
def robots():
    file = open("db/robots.txt", mode="r")
    text = file.read()
    file.close()
    return text


@application.route("/sitemap.txt")
def sitemap():
    file = open("db/sitemap.txt", mode="r")
    text = file.read()
    file.close()
    return text


@application.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == "__main__":
    socketio.run(application, host=host, debug=debug, allow_unsafe_werkzeug=True, port=port)
