function filterGames() {
    var input, filter, container, cards, i, txtValue;
    input = document.getElementById("gameSearch");
    filter = input.value.toLowerCase();
    container = document.getElementById("gameContainer");
    cards = container.getElementsByClassName("card-link");

    for (i = 0; i < cards.length; i++) {
        txtValue = cards[i].getAttribute("data-name");
        if (txtValue.indexOf(filter) > -1) {
            cards[i].style.display = "";
        } else {
            cards[i].style.display = "none";
        }
    }
}