function show_ach_text(text){
    let g_m = document.getElementById("g_m");
    document.getElementById("text").textContent = text;
    g_m.style.display = "block";
    window.location.hash = "#";
    window.location.hash = "#global";
}


function showdiv1(Div){
    var x = document.getElementById(Div);
    if(x.style.display=="none") {
        x.style.display = "block";
        return true;
    }
    x.style.display = "none";
    return false;
}


function send_ach(numer){
           $.ajax({
            url: '/b/send_ach',
            type: 'POST',
            dataType: 'json',
            contentType:'application/json',
            data: JSON.stringify({"numer": numer}),
            success: function(json){
                document.getElementById("btn_a" + numer).style.display = "none";
                let cont = document.getElementById("ach_cont");
                let div = document.getElementById("ach" + numer);
                let html = `<div>${div.innerHTML}</div>`;
                div.remove();
                cont.innerHTML += html;
            },
            error: function(err) {

                console.error(err);
        }
        });
}