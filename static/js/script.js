function sendQuestion() {
    const input = document.getElementById("user-input");
    const question = input.value.trim();

    if (question === "") {
        return;
    }

    addMessage(question, "user-message");

    input.value = "";

    fetch("/ask", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            question: question
        })
    })
    .then(response => response.json())
    .then(data => {
        addMessage(data.answer, "bot-message");
    })
    .catch(error => {
        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot-message"
        );

        console.error(error);
    });
}


function addMessage(message, className) {
    const chatBox = document.getElementById("chat-box");

    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${className}`;

    messageDiv.textContent = message;

    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;
}


function handleKeyPress(event) {
    if (event.key === "Enter") {
        sendQuestion();
    }
}
function clearChat() {
    const chatBox = document.getElementById("chat-box");

    chatBox.innerHTML = `
        <div class="message bot-message">
            Hello! 👋 Ask me a question about Python, AI, Machine Learning, NLP, Flask, or other technologies.
        </div>
    `;
}