# AI Chatbot

An intelligent conversational AI assistant powered by large language models. This chatbot delivers natural, context-aware responses with memory management, streaming output, and extensible tool integrations.

## Features

- **🤖 LLM-Powered Conversations** — Integrates with OpenAI GPT-4, Claude, or local models via LiteLLM
- **💾 Conversation Memory** — Maintains context across multi-turn conversations with configurable history limits
- **🔌 Tool Integrations** — Extensible plugin system for web search, file operations, APIs, and custom functions
- **⚡ Streaming Responses** — Real-time token streaming for responsive user experience
- **🔐 Security** — Built-in rate limiting, input validation, and content filtering
- **📊 Monitoring & Logging** — Structured logging, usage tracking, and performance metrics
- **🌐 Multi-Platform** — REST API, WebSocket support, and CLI interface

## Quick Start

### Prerequisites

- Python 3.10+
- pip or poetry
- API key for LLM provider (OpenAI, Claude, etc.)

### Installation

```bash
git clone https://github.com/yourusername/ai-chatbot.git
cd ai-chatbot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
