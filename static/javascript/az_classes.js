// Координаты стержней ЛАЗ, БАЗ, УСП
const AR_K = [[3, 4], [4, 3], [4, 5], [5, 4]]; // координаты стержней ЛАР
const LAZ_K = [[2,2], [2,4], [2, 6], [4, 2], [4, 6], [6, 2], [6, 4], [6, 6]]; // координаты стрежней ЛАЗ
const BAZ_K = [[1, 4], [3, 3], [3, 5], [4, 1], [4, 7], [5, 3], [5, 5], [7, 4]];
const YSP_K = [[1, 3], [1, 5], [3, 1], [3, 7], [5, 1], [5, 7], [7, 3], [7, 5]];


class TemporaryAlert{
    constructor(id_, type, does_stop){
        this.id = id_;
        this.time = 0;
        this.max_time = 10;
        this.does_stop = does_stop;
        this.type = type; // 1 - 2 - 3 - характеризует кому из операторов реагировать
    }

    show(){
        if (re.time % 2 == 0){
            start_alert(this.id);
        } else{
            stop_alert(this.id)
        }
    }

    delete_show(){
        if (this.does_stop){
            start_alert(this.id);
            return;
        } else {
            stop_alert(this.id);
        }

    }

    update(){
        this.time += 1;
        if (this.time >= this.max_time){
            this.delete_show();
            return true;
        }
        this.show();
        return false;
    }
}


class SAOR {
    constructor(){
        this.q_current = 0;
        this.v_total = 40.8;
        this.c_v = 36;
        this.v_w0 = 36;
        this.v_g0 = this.v_total - this.c_v;
        this.p1 = 9 * 1e6;
        this.work = false;
        this.time = 0;
        this.s_c = 0.004707;
        this.p0 = 6.5 * 1e6;
    }

    update(){
        if (this.work){
            this.update_v();
            console.log(this.c_v, "v")
            this.q_current = Math.sqrt((2 * (this.p_g() - this.p0)) / 1000) * this.s_c;
            this.time++;
            console.log(this.q_current * 3600, "saor_q", this.time, this.p_g(), this.c_v);
        }
    }

    update_v(){
        console.log((this.v_total - this.v_w0) * (this.v_total - this.v_w0) -
        (2 * this.s_c * this.s_c * this.s_c * this.p1 * this.v_g0 * this.time) / 1000)
        this.c_v = this.v_total - Math.sqrt(Math.abs((this.v_total - this.v_w0) * (this.v_total - this.v_w0) -
        (2 * this.s_c * this.s_c * this.s_c * this.p1 * this.v_g0 * this.time) / 1000));
    }

    p_g(){
        return (this.p1 * this.v_total) / (this.v_total - this.c_v);

    }

}

class Az{
    constructor(reactor){
        if (reactor.thermal_power / 1e6 >= 700){
            this.mode = 2; // 0 - откл 1- азс 2 -азср
        } else {
            this.mode = 1;
        }
        this.sound1 = false;
        this.sound2 = false;
        this.sound3 = false;
        this.az_run = false; // работает ли АЗ
        this.az_5 = 0; // идентефикация работы конкретной аварийной защиты
        this.az_1 = 0;
        this.az_2 = 0;
        this.az_b = 0;
        this.ar = false;
        this.reactor = reactor;
        this.power_ar = 0
        this.current_errors = [[], [], []];
        this.temporary_alert = [];
        this.period_power = 0;
        this.last_power = this.reactor.physical.thermal_power;
        this.last_bs1_level = this.reactor.bs1.v_inBS;
        this.last_bs2_level = this.reactor.bs2.v_inBS;
        this.ozr_ar = 0;
        this.time_stop_az = 0;
        this.power_SYZ = true;
        this.time_danger = 0;
        this.saor = new SAOR();
    }

    turn_on_or_down_ar(){
        this.ar = !this.ar;
        ui_power("lar_s", this.ar);
        if (!this.ar){
           this.temporary_alert.push(new TemporaryAlert('ar_turn_down', 2))
        }
    }

    turn_on_or_down_power_SYZ(){
        this.power_SYZ = !this.power_SYZ;
        if (this.power_SYZ){
            turn("key_power_btn", 0, "КОМ");
            if (this.ar){
                this.turn_on_or_down_ar();
            }
        } else {
            turn("key_power_btn", 1, "КОМ");
        }

    }

    set_w_ar(w){
        this.power_ar = w * 1e6;
    }


    set_position_ar(direction, speed){
        if (!this.power_SYZ && direction == 0){
            return;
        }
        this.ozr_ar = 0;
        for (let i = 0; i < AR_K.length; i++) {
            if (direction < 0){
                if (this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] + speed <= 100){
                    this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] += speed;
                } else{
                    this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] = 100;
                }
            } else {
                if (this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] - speed > 0) {
                    this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] -= speed;
                } else {
                    this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] = 0;
                }
            }
            this.ozr_ar += this.reactor.sterg[AR_K[i][0]][AR_K[i][1]];
            show_mnemo_i_j(this.reactor.sterg[AR_K[i][0]][AR_K[i][1]], AR_K[i][0], AR_K[i][1]);
        }
        this.ozr_ar /= 4;
    }

    set_position_laz(coord, direction, speed){
        if (coord == -1 | !this.power_SYZ){
            return;
        }
        show_mnemo(this.reactor);
        if (this.reactor.sterg[LAZ_K[coord][0]][LAZ_K[coord][1]] + direction * speed >= 0 & this.reactor.sterg[LAZ_K[coord][0]][LAZ_K[coord][1]] + direction * speed <= 100){
            this.reactor.sterg[LAZ_K[coord][0]][LAZ_K[coord][1]] += direction * speed;
            if (direction > 0){
                this.current_errors.push('alert_az')
            } else{
            // дописать удаление
            }
        }
    }

    update_laz(){
        let power_sek = this.power_ar / 7.6;
        let sek = calculate_power_sek(this.reactor.sterg);
        let s = 0;
        for (let i = 0; i < sek.length; i++) {
            for (let j = 0; j < sek[i].length; j++) {
                if ((i == 0 | i == 2) & (j == 0 | j == 2)){
                    s += sek[i][j] * (4 / 3);
                } else{
                    s += sek[i][j];
                }
            }
        }
        s /= 9;
        let color_mnemo = [];
        for (let i = 0; i < sek.length; i++) {
            for (let j = 0; j < sek[i].length; j++) {
                if ((i == 0 | i == 2) & (j == 0 | j == 2)){
                    if (sek[i][j] * 0.9 > s * (2 / 3)){
                        this.set_position_laz(get_s_number(i, j), -1, 2);
                        color_mnemo.push(2);
                    } else if (sek[i][j] < s * (2 / 3)) {
                        this.set_position_laz(get_s_number(i, j), 1, 2);
                        color_mnemo.push(1);
                    }
                } else{
                    if (sek[i][j] * 0.9 > s){
                        this.set_position_laz(get_s_number(i, j), -1, 2);
                        color_mnemo.push(2);
                    } else if (sek[i][j] < s) {
                        this.set_position_laz(get_s_number(i, j), 1, 2);
                        color_mnemo.push(1);
                    }
                }
            }
        }
//    ui_thermal_power_mnemo(color_mnemo);
    }

    set_pos_ar_on_h_p(speed, n){
        let cnt = 0;
        for (let i = 0; i < AR_K.length; i++) {
            if (this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] < 100 && this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] + speed <= 100){
                cnt += 1;
                this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] += speed;
                if (cnt == n){
                    break;
                }
            }
        }
    }

    set_pos_ar_d_h_p(speed, n){
        let cnt = 0;
        for (let i = 0; i < AR_K.length; i++) {
            if (this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] > 0 && this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] - speed >= 0){
                cnt += 1;
                this.reactor.sterg[AR_K[i][0]][AR_K[i][1]] -= speed;
                if (cnt == n){
                    break;
                }
            }
        }
    }

    update_ar(){
        if (this.ar && this.power_SYZ){
            if (this.reactor.physical.thermal_power / 1e6 > 2850 && this.power_ar / 1e6 == 3200){
                let r = (this.reactor.physical.thermal_power - this.power_ar) / 1e6;
                if (r < 0){
                    if (this.period_power < 0){
                        this.set_pos_ar_d_h_p(1, 1);
                    } else {
                        if (this.period_power > 4){
                            this.set_pos_ar_on_h_p(2, 1);
                        } else if (this.period_power > 1){
                            this.set_pos_ar_on_h_p(1, 1);
                        }
                    }
                } else {
                    if (this.reactor.physical.thermal_power / 1e6 > 3200){
                        if (this.period_power > 0.7){
                            this.set_pos_ar_on_h_p(1, 4);
                        } else if (this.period_power >= -2){
                            this.set_pos_ar_on_h_p(1, 2);
                        }
                    } if (this.period_power > 1){
                        this.set_pos_ar_on_h_p(1, 1);
                    }
                }
            } else {
                if (this.reactor.physical.rho_total > 0.0005){
                    this.set_position_ar(-1, calculate_speed_ar_rho(this.reactor.physical.rho_total));
                } else if (this.period_power > 7 && this.reactor.physical.rho_total > 0) {
                    this.set_position_ar(-1, calculate_speed_ar_power_speed(this.period_power));
                } else if (this.reactor.physical.thermal_power > this.power_ar && this.period_power > 0){
                    let r = (this.reactor.physical.thermal_power - this.power_ar) / 1e6;
                    this.set_position_ar(-1, calculate_speed_ar_power(r));
                } else if (this.reactor.physical.thermal_power < this.power_ar && this.period_power < 0){
                    let r =(this.power_ar - this.reactor.physical.thermal_power) / 1e6;
                    this.set_position_ar(1  , calculate_speed_ar_power(r));
                }
            }
//            this.update_laz();
        }

    }

    set_position_power(){
        var flag = true;
        var k = 0;
        for (let i = 0; i < 9; i++) {
            for (let j = 0; j < 9; j++) {
                if (YSP_K[k][0] == i && YSP_K[k][1] == j){
                    if (k + 1 < YSP_K.length){
                        k++;
                    }
                    continue;
                }
                if(this.reactor.sterg[i][j] < 100){
                    if (this.reactor.sterg[i][j] + 2 <= 100 && this.reactor.sterg[i][j] >= 0){
                        this.reactor.sterg[i][j] += 2;
                        flag = false;
                    } else{
                        this.reactor.sterg[i][j] = 100;
                    }
                }
                show_mnemo_i_j(this.reactor.sterg[i][j], i, j);
            }
        }
        return flag;
    }

    set_position_az5(){
        var flag = true;
        if (!this.power_SYZ){
            return;
        }
        for (let i = 0; i < 9; i++) {
            for (let j = 0; j < 9; j++) {
                if (this.reactor.sterg[i][j] == -1){
                    continue;
                }
                if(this.reactor.sterg[i][j] < 100){
                    if (this.reactor.sterg[i][j] + 10 <= 100 && this.reactor.sterg[i][j] >= 0){
                        this.reactor.sterg[i][j] += 10;
                        flag = false;
                    } else{
                        this.reactor.sterg[i][j] = 100;
                    }
                }
                show_mnemo_i_j(this.reactor.sterg[i][j], i, j);
            }
        }
        this.az_5 = !flag;
        if (flag){
            turn("az_btn", 0, "АЗ-5");
        }
        return flag;
    }

    set_position_baz(){
        var flag = true;
        let k = 0;
        for (let i = 0; i < 9; i++) {
            for (let j = 0; j < 9; j++) {
                let speed = 10;
                if (BAZ_K[k][0] == i && BAZ_K[k][1] == j){
                    speed = 25;
                    if (k + 1 < BAZ_K.length){
                        k++;
                    }
                }
                if(this.reactor.sterg[i][j] < 100){
                    if (this.reactor.sterg[i][j] + speed <= 100){
                        this.reactor.sterg[i][j] += speed;
                        flag = false;
                    } else{
                        this.reactor.sterg[i][j] = 100;
                    }
                }
                show_mnemo_i_j(this.reactor.sterg[i][j], i, j);
            }
        }
        this.az_b = !flag;
        if (flag){
            turn("baz_btn", 0, "БАЗ");
        }
        return flag;
    }

    az5(manual){
        if (manual || this.mode != 0){
            red_alert("az_call");
            if (!manual){
                setTimeout(() => {
                    send_ach(14);
                    this.az_5 = true;
                    if (this.ar){
                        this.turn_on_or_down_ar();
                    }
                }, 2000);
            } else {
                send_ach(16);
                this.az_5 = true;
                if (this.ar){
                        this.turn_on_or_down_ar();
                    }
            }
            turn("az_btn", 1, "АЗ-5");
            this.az_run = 1;

        }

    }

    baz(){
        turn("baz_btn", 1, "БАЗ");
        this.az_run = true;
        this.az_b = true;
    }

    check_az_work(){
        if (this.az_5 || this.az_1 || this.az_2 || this.az_b){
            this.az_run = true;
        } else{
            this.az_run = false;
        }
    }


    azs_start(){
        if (this.mode == 1){
            this.mode = 0;
            turn("azs_start", 0, "АЗС");
            stop_alert("azs_on");
            this.temporary_alert.push(new TemporaryAlert('azs_turn_down', 2, true))
        } else {
            this.mode = 1;
            turn("azs_start", 1, "АЗС");
            turn("azsr_start", 0, "АЗСР");
            green_alert("azs_on")
            stop_alert("azsr_on");
            stop_alert('azs_turn_down');
        }
    }

    azsr_start(){
        if (this.mode == 2){
            this.mode = 0;
            turn("azsr_start", 0, "АЗСР");
            stop_alert("azsr_on");
            this.temporary_alert.push(new TemporaryAlert('azsr_turn_down', 2, true))
        } else {
            this.mode = 2;
            turn("azsr_start", 1, "АЗСР");
            turn("azs_start", 0, "АЗС");
            stop_alert("azs_on");
            green_alert("azsr_on");
            stop_alert('azsr_turn_down');
        }
    }

    check_azs(){
        this.period_power = (this.reactor.physical.thermal_power - this.last_power) / 1e6;
        this.last_power = this.reactor.physical.thermal_power;
        if (this.period_power > 10 && this.mode == 1){
            this.current_errors.push("high_speed_power");
            if (!this.sound){
                this.sound = true;
                playAudio();
            }
            if (this.period_power > 15){
                this.az5();
                this.azs_start();
            }
            if (this.reactor.physical.thermal_power > 700){
//                this.azs_start();
            }
        }

    }
    check_azsr(){
        if (this.mode == 2){
             if (this.reactor.bs1.v_inBS < 55 || this.reactor.bs2.v_inBS < 55){
                this.az5();
            }
            if (this.period_power >= 20 && this.reactor.physical.rho_total > 0){
                this.az5()
            }
        }
    }


    check_error_alerts(){
        let flag = false;
        let viyb = [];
        let viyr = [];
        let viyt = [];

        if (this.reactor.physical.thermal_power / 1e6 > 3205){
            viyr.push("alert_power_q");
            if (this.reactor.physical.thermal_power / 1e6 >= 3250){
                this.az5();
            }
            if(this.reactor.physical.thermal_power / 1e6 > 3300){
                if (this.time_danger == 0){
                    global_error("Вы расплавляете реактор! Нужно понижать мощность!!");
                }
                this.time_danger++;
            }
        }
        if (this.ozr_ar > 50 & this.period_power > 0){
             viyr.push("m_ozr_ar");
        }
        if (this.reactor.physical.ozr < 5.78){
             viyr.push("m_ozr");
        }
        if (this.reactor.t1.obr > 3000){
             viyt.push("alert_high_turnovers1");
        }
        if ( this.reactor.t2.obr > 3000){
            viyt.push("alert_high_turnovers2");
        }
        if (this.reactor.t1.w_e > 500){
            viyt.push("alert_high_e_power_t1");
        }
        if (this.reactor.t2.w_e > 500){
            viyt.push("alert_high_e_power_t2");
        }
        if (this.reactor.t1.broken){
            viyt.push("error_t1");
        }
        if (this.reactor.t2.broken){
            viyt.push("error_t2");
        }

        if (this.reactor.physical.T_2_H2O >= 260){
            viyb.push("alert_high_temperature2");
        }
        if (this.reactor.bs1.T_H2O > 271){
            viyb.push("alert_high_temperatureBS1");
        }
        if (this.reactor.bs2.T_H2O > 271){
            viyb.push("alert_high_temperatureBS2");
        }
        if (this.reactor.bs1.v_inBS >= 70){
            if (this.reactor.bs1.v_inBS >= 74){
                viyb.push("level_down1");
                this.reactor.bs1.level_down();
            }
            viyb.push("h_high_water_level_BS1");
        }
        if (this.reactor.bs2.v_inBS >= 70){
            if (this.reactor.bs2.v_inBS >= 74){
                viyb.push("level_down2");
                this.reactor.bs2.level_down();
            }
            viyb.push("h_high_water_level_BS2");
        }
        if(this.az_5){
            viyr.push("alert_az_5");
        }
         if(this.az_b){
            viyr.push("alert_baz");
        }
        if(this.az_1){
            viyr.push("alert_az_1");
        }
        if(this.az_2){
            viyr.push("alert_az_2");
        }
        if (!this.power_SYZ){
            viyr.push("mode_kom");
        }
        var k = Object.keys(this.reactor.gcn);
        for (i = 0; i < k.length; i++){
            if  (this.reactor.gcn[k[i]].broken){
                viyb.push(`${k[i]}_error`);
            };
        }
        if (this.reactor.bs1.v_inBS < 66){
            viyb.push("h_lower_water_level_BS1");
        }
        if (this.reactor.bs2.v_inBS < 66){
            viyb.push("h_lower_water_level_BS2");
        }
        if (this.reactor.bs1.v_inBS - this.last_bs1_level > 0.1){
            viyb.push("bs1_level_up");
        }
        if (this.reactor.bs2.v_inBS - this.last_bs2_level > 0.1){
            viyb.push("bs2_level_up");
        }
        if (this.saor.work){
            viyb.push("saor");
        }
        var k = Object.keys(this.reactor.bs2.condition);
        let tk_broke_f = true;
        for (i = 0; i < k.length; i++){
            if (this.reactor.bs2.condition[k[i]]){
                viyb.push("tk_broke");
                tk_broke_f = false;
                break;
            }
        }
        if (tk_broke_f){
            var k = Object.keys(this.reactor.bs1.condition);
            for (i = 0; i < k.length; i++){
                if (this.reactor.bs1.condition[k[i]]){
                    viyb.push("tk_broke");
                    break;
                }
            }
        }
        if (this.reactor.physical.rho_total > 0.00055){
            viyr.push("high_rho_total");
        }
        let c_e = [...viyr, ...viyb, ...viyt];
        if (viyr.length != 0 && !this.sound1 && viyr.length > this.current_errors[0].length){
            this.sound1 = true;
            playAudio(1);
        }
        if (viyb.length != 0 && !this.sound2 && viyb.length > this.current_errors[1].length){
            this.sound2 = true;
            playAudio(2);
        }
        if (viyt.length != 0 && !this.sound3 && viyt.length > this.current_errors[2].length){
            this.sound3 = true;
            playAudio(3);
        }
        if (this.sound1 && viyr.length == 0){
            this.sound1 = false;
            document.getElementById("play1").pause();
        }
        if (this.sound2 && viyb.length == 0){
            this.sound2 = false;
            document.getElementById("play2").pause();
        }
        if (this.sound3 && viyt.length == 0){
            this.sound3 = false;
            document.getElementById("play3").pause();
        }
        for (let i = 0; i < c_e.length; i++){
            if (this.reactor.time % 2 == 0 ){
                start_alert(c_e[i]);
            } else {
                stop_alert(c_e[i]);
            }
        }
        for (let i = 0; i < this.current_errors.length; i++){
            for (let j = 0; j < this.current_errors[i].length; j++){
                if (!c_e.includes(this.current_errors[i][j])){
                    stop_alert(this.current_errors[i][j]);
                }
            }
        }
        this.current_errors = [viyr, viyb, viyt];
    }

    stop_sound(id_){
        if (id_ == 1){
            this.sound1 = false;
        } else if (id_ == 2){
            this.sound2 = false;
        } else {
            this.sound3 = false;
        }
        document.getElementById("play" + id_).pause();
    }

    stop_az(){
        this.time_stop_az = 5;
    }

    update(){
//        this.saor.update();
        if (this.time_stop_az > 0){
            this.time_stop_az -= 1;
            this.az_run = false;
        }
        if (!this.power_SYZ){
            this.set_position_power();

        }
        if (this.az_run){
            if (this.az_5){
                this.set_position_az5();
            }
            if (this.az_b){
                this.set_position_baz();
            }
        }
        this.check_error_alerts();
        this.check_az_work();
        this.update_ar();
        this.check_azs();
        this.check_azsr();
        var c_index = [];
        for (let i = 0; i < this.temporary_alert.length; i++){
            if (this.temporary_alert[i].update()){
                c_index.push(i);
            }
        }
        for (let i = 0; i < c_index.length; i++){
            this.temporary_alert.splice(c_index[i], 1);
        }
        this.last_bs1_level = this.reactor.bs1.v_inBS;
        this.last_bs2_level = this.reactor.bs2.v_inBS;
        return this.az_run;
    }
}


class DAz extends Az{
    az5(manual){
        red_alert("az_call");
        socket.emit("method_send", {"room": room_id, "function": "az5", "manual": manual});
    }

    baz(){
        socket.emit("method_send", {"room": room_id, "function": "baz"});
    }

    set_w_ar(w){
        socket.emit("set_w_ar", {"w": w, "room": room_id});
    }

    turn_on_or_down_ar(){
        socket.emit("method_send", {"room": room_id, "function": "turn_on_or_down_ar"});
    }

    turn_on_or_down_power_SYZ(){
        socket.emit("method_send", {"room": room_id, "function": "turn_on_or_down_power_SYZ"});
    }

    stop_az(){
        socket.emit("method_send", {"room": room_id, "function": "stop_az"});
    }

    update_ar(){}

    check_azsr(){}

    check_azs(){}

    azs_start(){
        socket.emit("method_send", {"room": room_id, "function": "azs_start"});
    }

    azsr_start(){
        socket.emit("method_send", {"room": room_id, "function": "azsr_start"});
    }


}


function get_s_number(i, j){
    let res = get_sektor_number(i, j);
    if (res >= 4){
        if (res == 4){
            return -1;
        }
        return res - 1
    }
    return res;
}


function calculate_speed_ar_power(r){
    if (r < 3){
        return 0;
    }
    if (r > 50){
        return 5;
    } else if (r > 30){
        return 4;
    } else if (r > 25) {
        return 3;
    }
    return 2;
}


function calculate_speed_ar_rho(rho){
    if (rho > 0.001){
        return 5;
    } else if (rho > 0.0008){
        return 4;
    } else if (rho > 0.0007) {
        return 3;
    } else if (rho > 0.00055){
        return 2;
    }
    return 1;
}


function calculate_speed_ar_power_speed(speed){
    if (speed < 15){
        return 1;
    } else if (speed < 40){
        return 2;
    } else {
        return 3;
    }
}

function calculate_power_sek(sterg){
        let sek = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
        for (let i = 0; i < sterg.length; i++) {
            let k = 1;
            if (i < 3){
                k = 0;
            }  else if (i > 5){
                k = 2;
            }
            for (let j = 0; j < sterg[i].length; j++) {
                if (sterg[i][j] == -1){
                    continue;
                }
                if (j < 3){
                    sek[k][0] += sterg[i][j];
                } else if (j > 5){
                    sek[k][2] += sterg[i][j];
                } else {
                    sek[k][1] += sterg[i][j];
                }
            }
        }
        return sek;
    }

function check_sek_power(sek, power){
    power /= (1e6 * 7);

}


function get_sektor_number(i, j){
    let x = Math.floor(i / 3);
    let y = Math.floor(j / 3);
    return x * 3 + y;
}
