const path = window.location.pathname;
const roomName = path.split('/')[2];

// Подключение к WebSocket
const chatSocket = new WebSocket(
    `ws://${window.location.host}/ws/chat/${roomName}/`
);

// Обработка входящих сообщений
chatSocket.onmessage = function(e) {
    const data = JSON.parse(e.data);
    const message = `${data.sender}: ${data.message}`;
    const messageElement = document.createElement('div');
    messageElement.textContent = message;
    document.querySelector('#chat-log').appendChild(messageElement);
};

// Отправка сообщений
document.querySelector('#chat-message-input').onkeyup = function(e) {
    if (e.key === 'Enter') {
        const messageInput = document.querySelector('#chat-message-input');
        const message = messageInput.value;
        chatSocket.send(JSON.stringify({
            'message': message
        }));
        messageInput.value = '';
    }
};

// Обработка закрытия соединения
chatSocket.onclose = function(e) {
    console.error('Chat socket closed unexpectedly');
};
