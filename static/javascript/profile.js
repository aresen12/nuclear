function show_ach_text(text){
    let g_m = document.getElementById("g_m");
    document.getElementById("text").textContent = text;
    g_m.style.display = "block";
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