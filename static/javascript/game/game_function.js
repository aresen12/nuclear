function get_data_start_teach(){
    $.ajax({
        url: `/b/get_data_start/w0`,
        type: 'GET',
        dataType: 'json',
        contentType:'application/json',
        success: function(json){
            load_data_DB(json);
            start_UI(re);
            console.log(json)
            },
        error: function(err) {
            console.error(err);
        }
});

}


function get_data_start_task(condition){
    $.ajax({
        url: `/b/get_data_start/${condition}`,
        type: 'GET',
        dataType: 'json',
        contentType:'application/json',
        success: function(json){
            load_data_DB(json);
            start_UI(re);
            document.getElementById('global_error_d').style.display = "none";
            document.getElementById('game_select_d').style.display = "none";
        },
        error: function(err) {
            console.error(err);
        }
});
}



function send_ach(numer){
    if (!game.achievement.includes(numer)){
        $.ajax({
            url: '/b/send_ach',
            type: 'POST',
            dataType: 'json',
            contentType:'application/json',
            data: JSON.stringify({"numer": numer}),
            success: function(json){
                alert_ach(numer);
                game.achievement.push(numer);
            },
            error: function(err) {

                console.error(err);
        }
        });
    }
}


function send_win(){
    $.ajax({
    url: '/win_game',
    type: 'POST',
    dataType: 'json',
    contentType:'application/json',
    data: JSON.stringify({"id_task": game.id_task}),
    success: function(json){
        },
    error: function(err) {
        console.error(err);
    }
});
}


function alert_ach(number, type=1){
    let types = {1: ["usual", 10, "обычное"], 2: ["unusual", 25, "необычное"], 3: ["rare", 50, "редкое"], }
    let div = document.createElement("div");
    console.log(game.ach_text);
    div.classList = `alert-ach flex-div ${types[type][0]}`;
    div.innerHTML = `<img class="icon-ach" src="/static/img/achievement/${game.ach_text[number][2]}"><div>
        <div class="flex-div"><div class="${types[type][0]}-text">Достижение получено</div> <button class="close-btn" onclick="document.getElementById('alert_cont').innerHTML = ''">✕</button></div>
        <h2 class="title-ach">${game.ach_text[number][0]}</h1>
        <div class="about-ach">${game.ach_text[number][1]}</div>
        <div class="flex-div">
        <div class="${types[type][0]}-name">${types[type][2]}</div>
        <div>+${types[type][1]}</div>
        </div>
    </div>`;
    document.getElementById('alert_cont').appendChild(div);
}