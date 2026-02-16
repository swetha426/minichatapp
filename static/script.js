let token = "";

function signup() {
    fetch("/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            username: username.value,
            password: password.value
        })
    }).then(res => res.json()).then(alertMessage);
}

function login() {
    fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            username: username.value,
            password: password.value
        })
    })
    .then(res => res.json())
    .then(data => {
        token = data.access_token;
        document.getElementById("auth").style.display = "none";
        document.getElementById("chat").style.display = "block";
        loadMessages();
    });
}

function sendMessage() {
    fetch("/send", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: JSON.stringify({ message: message.value })
    });
    message.value = "";
}

function loadMessages() {
    fetch("/messages", {
        headers: {
            "Authorization": "Bearer " + token
        }
    })
    .then(res => res.json())
    .then(data => {
        chatBox.innerHTML = "";
        data.forEach(m => {
            chatBox.innerHTML += `<p><b>${m.username}</b>: ${m.message}</p>`;
        });
    });
    setInterval(loadMessages, 1500);
}

function alertMessage(data) {
    alert(data.message || data.error);
}
