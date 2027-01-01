from flask import request
from flask_login import current_user
from flask_socketio import emit, SocketIO, join_room, leave_room, rooms
from data import db_session
from data.reactor import Reactor
from data.chat import Chat
from data.my_orm.engine import SessionDB
from data.my_orm.message import new_mess, Message, new_emoji

socketio = SocketIO(cors_allowed_origins="*")


@socketio.on('connect')
def handle_connect():
    # if current_user.is_authenticated:
    #     join_room(f'u{current_user.id}')
    client_sid = request.sid  # Получаем SID клиента
    # Можно отправить SID обратно клиенту
    emit('server_sid_response', {'sid': client_sid})


@socketio.on("connect_rc")
def send_connect(data):
    emit("connect_rc_user", {"code": 200, "main_sid": data["main_sid"]}, room=data["sid"])


@socketio.on('join')
def on_join(data):
    l_r = rooms(sid=request.sid)
    room = data['room']
    if not (room in l_r):
        join_room(room)
        db_sess = db_session.create_session()
        r = db_sess.get(Reactor, room)
        if not (r is None):
            r.cnt_player += 1
            db_sess.commit()
        if current_user.is_authenticated:
            emit('join_event', {"name": current_user.name}, to=room)
            if not (r is None) and r.main_player == current_user.id:
                emit("join_main_player", to=room)
        db_sess.close()


@socketio.on('room_message')
def room_message(data):
    db_sess = db_session.create_session()
    if current_user.is_authenticated:
        my_sess = SessionDB(f"db/chats/chat{data['room'][4:]}.db")
        mess = new_mess(data['message'], current_user.id, current_user.name, data["html"])
        my_sess.add(mess)
        my_sess.commit()
        my_sess.close()
        emit('message', {"message": data['message'], "time": mess.get_time(), "id_m": mess.id.value,
                         "file2": mess.img.value, "html": data["html"], "name": current_user.name,
                         "read": 0, "id_sender": current_user.id,
                         "type": mess.type.value}, to=data['room'])
    db_sess.close()


@socketio.on("emoji")
def send_emoji(data):
    db_sess = SessionDB(f"db/chats/chat{data['chat_id'][4:]}.db")
    mess = new_emoji(data["value"], data["id_mess"], current_user.id, current_user.name)
    db_sess.add(mess)
    db_sess.commit()
    emit('emoji_client', {"id_emoji": mess.id.value, "id_mess": data["id_mess"], "name": mess.name_sender.value,
                          "id_sender": current_user.id, "value": data["value"]}, to=data["chat_id"])
    db_sess.close()


@socketio.on('leave')
def on_leave(data):
    room = data['room']
    leave_room(room)
    db_sess = db_session.create_session()
    r = db_sess.query(Reactor).filter(Reactor.id == room).first()
    if r.cnt_player - 1 > 0:
        r.cnt_player -= 1
    else:
        r.cnt_player = 0
        r.activiti = False
    db_sess.commit()
    db_sess.close()
    if current_user.is_authenticated:
        emit('leave_event', {"name": current_user.name}, to=room)


@socketio.on("chosen_delete")
def chosen_delete(data):
    emit("chosen_delete", data, to=data['room'])


@socketio.on("pause_reactor")
def pause_reactor(data):
    db_sess = db_session.create_session()
    reactor = db_sess.query(Reactor).filter(Reactor.id == data["room"]).first()
    if current_user.is_authenticated and reactor.main_player == current_user.id:
        reactor.activiti = False
        db_sess.commit()
    db_sess.close()
    emit("pause_reactor", to=data["room"])


@socketio.on("set_w_ar")
def set_w_ar(data):
    emit("set_w_ar", data, to=data['room'])


@socketio.on("set_unset_down_direction")
def set_unset_down_direction(data):
    emit("set_unset_down_direction", data, to=data['room'])


@socketio.on('disconnect')
def handle_disconnect():
    rooms_list = list(rooms())
    db_sess = db_session.create_session()
    for room in rooms_list:  # Создаём копию, чтобы безопасно менять ключи
        leave_room(room)
        try:
            room = int(room)
            r = db_sess.get(Reactor, int(room))
            if not (r is None):
                if r.cnt_player - 1 >= 0:
                    r.cnt_player -= 1
                else:
                    r.cnt_player = 0
                    r.activiti = False
        except ValueError:
            print("er", room)
    db_sess.commit()
    db_sess.close()


@socketio.on("chosen_current")
def chosen_current(data):
    emit("chosen_current", data, to=data['room'])


@socketio.on("update")
def update(data):
    emit("update", data, to=data['room'])


@socketio.on("set_unset_up_direction")
def set_unset_up_direction(data):
    emit("set_unset_up_direction", data, to=data['room'])


@socketio.on("connect_other_room_server")
def connect_other_room_a(data):
    data["id_device"] = request.sid
    emit("connect_other_room", data, to=data['room'])


@socketio.on("set_speed_SYZ")
def set_speed_SYZ(data):
    emit("set_speed_SYZ", data, to=data['room'])


@socketio.on("turn_btn")
def turn_btn(data):
    emit("turn_btn", data, to=data['room'])


@socketio.on("active_viyb")
def active_viyb(data):
    emit("active_viyb", data, to=data['room'])


@socketio.on("m_p")
def m_p(data):
    emit("m_p", data, to=data['room'])


@socketio.on("method_send")
def method_send(data):
    emit("method_send", data, to=data['room'])
