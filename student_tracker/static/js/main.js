document.addEventListener("DOMContentLoaded", () => {
    // Chatbot Toggle Logic
    const chatbotWidget = document.getElementById("chatbot-widget");
    const chatbotHeader = document.getElementById("chatbot-header");
    const chatInput = document.getElementById("chat-input");
    const chatSendBtn = document.getElementById("chat-send");
    const chatMessages = document.getElementById("chat-messages");

    if (chatbotHeader) {
        chatbotHeader.addEventListener("click", () => {
            chatbotWidget.classList.toggle("collapsed");
        });
    }

    const appendMessage = (text, sender) => {
        const msgDiv = document.createElement("div");
        msgDiv.classList.add("message", sender, "fade-in");
        msgDiv.textContent = text;
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    };

    const handleSend = () => {
        const text = chatInput.value.trim();
        if (text) {
            appendMessage(text, "user");
            chatInput.value = "";
            
            // Call the Django Chatbot API
            fetch('/ai/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: text })
            })
            .then(response => response.json())
            .then(data => {
                appendMessage(data.reply, "bot");
                if (data.action === 'login' || data.action === 'logout') {
                    setTimeout(() => window.location.href = '/login/', 1500);
                } else if (data.action === 'signup') {
                    setTimeout(() => window.location.href = '/signup/', 1500);
                }
            })
            .catch(error => {
                appendMessage("Sorry, I am having trouble connecting to the server.", "bot");
            });
        }
    };

    if (chatSendBtn) {
        chatSendBtn.addEventListener("click", handleSend);
    }

    if (chatInput) {
        chatInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter") handleSend();
        });
    }
});
