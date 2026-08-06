let userId = null;
console.log("Script loaded, userId:", userId);

async function login() {
  const name = document.getElementById("name").value;
  const email = document.getElementById("email").value;
  
  if (!name || !email) return;

  const btn = document.querySelector('button');
  const originalText = btn.innerText;
  btn.innerText = 'Connecting...';
  btn.disabled = true;

  try {
    localStorage.removeItem("userId");
    const response = await fetch("http://127.0.0.1:8000/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email })
    });
    
    const data = await response.json();
    userId = data.user_id;
    localStorage.setItem("userId", data.user_id);
    window.location.href = "chat.html";
  } catch (e) {
    btn.innerText = originalText;
    btn.disabled = false;
    alert("Could not connect to the server.");
  }
}

// Allows hitting 'Enter' to send
function handleKeyPress(event) {
  if (event.key === "Enter") {
    sendMessage();
  }
}

function scrollToBottom() {
  const messages = document.getElementById("messages");
  messages.scrollTop = messages.scrollHeight;
}

function showTypingIndicator() {
  const messages = document.getElementById("messages");
  const indicatorId = 'typing-' + Date.now();
  
  const wrapper = document.createElement('div');
  wrapper.className = 'message-wrapper bot';
  wrapper.id = indicatorId;
  wrapper.innerHTML = `
    <div class="sender-name">Notion Assistant</div>
    <div class="typing-indicator">
      <span></span><span></span><span></span>
    </div>
  `;
  
  messages.appendChild(wrapper);
  scrollToBottom();
  return indicatorId;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

async function sendMessage() {
  const promptInput = document.getElementById("prompt");
  const prompt = promptInput.value.trim();
  if (!prompt) return;

  const userId = localStorage.getItem("userId");
  
  addMessage("You", prompt, "user");
  promptInput.value = "";
  
  const indicatorId = showTypingIndicator();

  try {
    const response = await fetch(`http://127.0.0.1:8000/users/${userId}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt })
    });

    const data = await response.json();
    removeTypingIndicator(indicatorId);
    addMessage("Notion Assistant", data.bot_response, "bot");
  } catch (e) {
    removeTypingIndicator(indicatorId);
    addMessage("System", "Could not connect to the server.", "bot");
  }
}

function addMessage(sender, text, type) {
  const messages = document.getElementById("messages");
  const wrapper = document.createElement('div');
  wrapper.className = `message-wrapper ${type}`;
  
  // Format markdown-like newlines if any
  const formattedText = text.replace(/\n/g, '<br>');

  wrapper.innerHTML = `
    <div class="sender-name">${sender}</div>
    <div class="message-bubble">${formattedText}</div>
  `;
  
  messages.appendChild(wrapper);
  scrollToBottom();
}

async function getChatHistory() {
  const userId = localStorage.getItem("userId");
  if (!userId) {
    window.location.href = "login.html";
    return;
  }

  try {
    const response = await fetch(`http://127.0.0.1:8000/users/${userId}/chat`);
    const data = await response.json();
    
    // Clear initial loading state if any
    document.getElementById("messages").innerHTML = "";

    data.chat_history.forEach(chat => {
        const type = chat.type.trim() === "user" ? "user" : "bot";
        const sender = type === "user" ? "You" : "Notion Assistant";
        addMessage(sender, chat.chat, type);
    });
  } catch (e) {
    console.error("Could not load history", e);
  }
}

async function connectNotion() {
  const linkInput = document.getElementById("notionLinkInput");
  const link = linkInput.value.trim();
  if (!link) return;

  const btn = document.getElementById("notionSubmit");
  const status = document.getElementById("notionStatus");
  const userId = localStorage.getItem("userId");

  btn.innerText = "Connecting...";
  btn.disabled = true;
  status.innerText = "";
  status.style.color = "var(--text-muted)";

  try {
    const res = await fetch(`http://127.0.0.1:8000/users/${userId}/integrations/notion`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ link })
    });
    
    const data = await res.json();
    if (res.ok) {
      status.innerText = "Successfully connected and ingested into RAG!";
      status.style.color = "#10b981"; // green
      linkInput.value = "";
      setTimeout(() => {
        document.getElementById('notionModal').style.display = 'none';
        btn.innerText = "Connect";
        btn.disabled = false;
        status.innerText = "";
      }, 2000);
    } else {
      status.innerText = data.detail || "Failed to connect.";
      status.style.color = "#ef4444"; // red
      btn.innerText = "Connect";
      btn.disabled = false;
    }
  } catch (e) {
    status.innerText = "Network error. Make sure the server is running.";
    status.style.color = "#ef4444";
    btn.innerText = "Connect";
    btn.disabled = false;
  }
}