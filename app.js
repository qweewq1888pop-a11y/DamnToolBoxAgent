/**
 * AI Agent - Frontend Application
 */

class AIAgentApp {
    constructor() {
        this.messagesContainer = document.getElementById('messages');
        this.welcomeMessage = document.getElementById('welcomeMessage');
        this.chatForm = document.getElementById('chatForm');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.statusIndicator = document.getElementById('statusIndicator');

        this.isLoading = false;

        this.init();
    }

    init() {
        // Event listeners
        this.chatForm.addEventListener('submit', (e) => this.handleSubmit(e));
        this.clearBtn.addEventListener('click', () => this.clearChat());

        // Auto-resize textarea
        this.messageInput.addEventListener('input', () => this.autoResize());

        // Enter to send (Shift+Enter for new line)
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSubmit(e);
            }
        });

        // Example prompts
        document.querySelectorAll('.example-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const prompt = btn.dataset.prompt;
                this.messageInput.value = prompt;
                this.handleSubmit(new Event('submit'));
            });
        });

        // Check status
        this.checkStatus();
        setInterval(() => this.checkStatus(), 10000);
    }

    autoResize() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 150) + 'px';
    }

    async checkStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();

            const dot = this.statusIndicator.querySelector('.status-dot');
            const text = this.statusIndicator.querySelector('.status-text');

            if (data.model_loaded) {
                dot.className = 'status-dot connected';
                text.textContent = 'Hazır';
            } else {
                dot.className = 'status-dot';
                text.textContent = 'Model yükleniyor...';
            }
        } catch (error) {
            const dot = this.statusIndicator.querySelector('.status-dot');
            const text = this.statusIndicator.querySelector('.status-text');
            dot.className = 'status-dot error';
            text.textContent = 'Bağlantı hatası';
        }
    }

    async handleSubmit(e) {
        e.preventDefault();

        const message = this.messageInput.value.trim();
        if (!message || this.isLoading) return;

        // Hide welcome, show messages
        this.welcomeMessage.style.display = 'none';

        // Add user message
        this.addMessage('user', message);

        // Clear input
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';

        // Show loading
        this.setLoading(true);
        const loadingEl = this.addLoadingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message })
            });

            if (!response.ok) {
                throw new Error('API yanıt vermedi');
            }

            const data = await response.json();

            // Remove loading
            loadingEl.remove();

            // Add assistant message
            this.addMessage('assistant', data.response, data.tool_calls);

        } catch (error) {
            loadingEl.remove();
            this.addMessage('assistant', `❌ Hata: ${error.message}`);
        } finally {
            this.setLoading(false);
        }
    }

    addMessage(role, content, toolCalls = []) {
        const messageEl = document.createElement('div');
        messageEl.className = `message ${role}`;

        const avatar = role === 'assistant' ? '🤖' : '👤';

        let toolCallsHtml = '';
        if (toolCalls && toolCalls.length > 0) {
            const toolCallItems = toolCalls.map(tc => `
                <div class="tool-call">
                    <div class="tool-call-header">
                        <span class="tool-call-name">${this.getToolEmoji(tc.name)} ${tc.name}</span>
                    </div>
                    <div class="tool-call-args">${JSON.stringify(tc.arguments, null, 2)}</div>
                    <div class="tool-call-result">${this.escapeHtml(tc.result)}</div>
                </div>
            `).join('');

            toolCallsHtml = `
                <div class="tool-calls">
                    <div class="tool-calls-header">Kullanılan Araçlar</div>
                    ${toolCallItems}
                </div>
            `;
        }

        messageEl.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                ${this.formatContent(content)}
                ${toolCallsHtml}
            </div>
        `;

        this.messagesContainer.appendChild(messageEl);
        this.scrollToBottom();
    }

    addLoadingIndicator() {
        const loadingEl = document.createElement('div');
        loadingEl.className = 'message assistant';
        loadingEl.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="loading-indicator">
                <div class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
                <span>Düşünüyorum...</span>
            </div>
        `;

        this.messagesContainer.appendChild(loadingEl);
        this.scrollToBottom();

        return loadingEl;
    }

    getToolEmoji(toolName) {
        const emojis = {
            'web_search': '🌐',
            'read_file': '📄',
            'write_file': '✏️',
            'run_command': '⚡',
            'list_directory': '📁'
        };
        return emojis[toolName] || '🔧';
    }

    formatContent(content) {
        // Basic markdown-like formatting
        let formatted = this.escapeHtml(content);

        // Bold
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Code blocks
        formatted = formatted.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');

        // Inline code
        formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');

        // Links
        formatted = formatted.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>');

        // Line breaks
        formatted = formatted.replace(/\n/g, '<br>');

        return formatted;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    setLoading(loading) {
        this.isLoading = loading;
        this.sendBtn.disabled = loading;
        this.messageInput.disabled = loading;
    }

    scrollToBottom() {
        const chatContainer = document.getElementById('chatContainer');
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    async clearChat() {
        try {
            await fetch('/api/clear', { method: 'POST' });

            this.messagesContainer.innerHTML = '';
            this.welcomeMessage.style.display = 'flex';

        } catch (error) {
            console.error('Clear failed:', error);
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new AIAgentApp();
});
