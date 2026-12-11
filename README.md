# telegram-ai-coach

Telegram assistant bot built on **aiogram 3 + OpenAI**, with onboarding and coaching scenarios.

## Features

- Multi-step conversation scenarios (coaching, onboarding)
- Adaptive system prompts via OpenAI
- Storage of users, chat history and progress
- FSM states for multi-step dialogs

## Structure

```
telegram-ai-coach/
├── bot.py                  # Entry point, bot initialization
├── handlers.py             # Command and message handlers
├── states.py               # FSM states
├── database.py             # User and history storage
├── openai_service.py       # OpenAI API integration
├── prompts.py              # System prompts
├── coaching_scenarios.py   # Coaching scenarios
└── requirements.txt
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env  # if needed
# fill in TELEGRAM_BOT_TOKEN and OPENAI_API_KEY in .env

python bot.py
```

## Environment variables (`.env`)

| Variable | Description |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `OPENAI_API_KEY` | OpenAI API key |
