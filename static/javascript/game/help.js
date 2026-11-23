class Helper{
    constructor(reactor){
        this.r = reactor;
        this.active_f = false;
    }

    check(){
        if (this.active_f){
            this.update();
        }
    }

    active(){
        this.active_f = !this.active_f;
    }

}


class Viyr extends Helper{
    update(){

    }
}


class Viyb extends Helper{
    update(){
        let bs1_s = this.r.bs1.v_inBS - this.r.bs1.l_v;
        let bs2_s = this.r.bs2.v_inBS - this.r.bs2.l_v;
//        let bs2_pv = reactor.gcn["4_n"].g + reactor.gcn["4_a"].g;
//        let bs1_pv = reactor.gcn["3_n"].g + reactor.gcn["3_a"].g;
        if (this.r.bs1.v_inBS < 68 && bs1_s < 0){
             if (!this.r.gcn["3_n"].broken){
                if (this.r.gcn["3_n"].work){
                    this.r.gcn["3_n"].g += 100;
                } else {
                    this.r.gcn["3_n"].turn_on_or_down();
                }
            } else if (!this.r.gcn["3_a"].broken){
                if (this.r.gcn["3_a"].work){
                    this.r.gcn["3_a"].g += 100;
                } else {
                    this.r.gcn["3_a"].turn_on_or_down();
                }
            }
        } else if (this.r.bs1.v_inBS > 72 && bs1_s > 0){
            if (!this.r.gcn["3_n"].broken){
                if (this.r.gcn["3_n"].work && this.r.gcn["3_n"].g > 100){
                    this.r.gcn["3_n"].g -= 100;
                } else {
                    this.r.gcn["3_n"].turn_on_or_down();
                }
            } else if (!this.r.gcn["3_a"].broken){
                if (this.r.gcn["3_a"].work && this.r.gcn["3_a"].g > 100){
                    this.r.gcn["3_a"].g -= 100;
                } else {
                    this.r.gcn["3_a"].turn_on_or_down();
                }
            }
        }


        if (this.r.bs2.v_inBS < 68 && bs2_s < 0){
            if (!this.r.gcn["4_n"].broken){
                if (this.r.gcn["4_n"].work){
                    this.r.gcn["4_n"].g += 100;
                } else {
                    this.r.gcn["4_n"].turn_on_or_down();
                }
            } else if (!this.r.gcn["4_a"].broken){
                if (this.r.gcn["4_a"].work){
                    this.r.gcn["4_a"].g += 100;
                } else {
                    this.r.gcn["4_a"].turn_on_or_down();
                }
            }
        } else if (this.r.bs2.v_inBS > 72 && bs2_s > 0){
            if (!this.r.gcn["4_n"].broken){
                if (this.r.gcn["4_n"].work && this.r.gcn["4_n"].g > 100){
                    this.r.gcn["4_n"].g -= 100;
                } else {
                    this.r.gcn["4_n"].turn_on_or_down();
                }
            } else if (!this.r.gcn["4_a"].broken){
                if (this.r.gcn["4_a"].work && this.r.gcn["4_a"].g > 100){
                    this.r.gcn["4_a"].g -= 100;
                } else {
                    this.r.gcn["4_a"].turn_on_or_down();
                }
            }
        }
    }
}


class DViyb extends Viyb{

    active() {
               socket.emit("active_viyb", {"room": room_id});
    }
}

class Viyt extends Helper{
    update(power_use){
        if (!this.r.t1.broken){
            if (this.r.t1.obr == 0){
                this.r.t1.set_unset_up_direction()
                if (this.r.bs1.m_sep > 280){
                    this.r.t1.start()
                }
            } else if (this.r.t1.obr == 3000 && this.r.t1.g_max < 2800) {
                   this.r.t1.set_unset_up_direction()
            } else{
                this.r.t1.direction = 0;
            }
        }
        if (!this.r.t2.broken){
            if (this.r.t2.obr == 0){
                this.r.t2.set_unset_up_direction()
                if (this.r.bs2.m_sep > 280){
                    this.r.t2.start()
                }
            } else if (this.r.t2.obr == 3000 && this.r.t2.g_max < 2800) {
                   this.r.t2.set_unset_up_direction()
            } else{
                this.r.t2.direction = 0;
            }
        }
         if (this.r.tsn.w_e / 1e3 < 20){
             this.r.gcn["1_n"].source_power = 3;
             this.r.gcn["3_n"].source_power = 3;
             this.r.gcn["2_n"].source_power = 4;
             this.r.gcn["4_n"].source_power = 4;
        } else if (this.r.tsn.w_e / 1e3 > 30){
             this.r.gcn["1_n"].source_power = 5;
             this.r.gcn["2_n"].source_power = 5;
             this.r.gcn["3_n"].source_power = 5;
             this.r.gcn["4_n"].source_power = 5;
        }
    }
}