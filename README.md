# BENAI1

A small local chat app that connects a browser UI to an Ollama model running on your own computer. It does not use a paid AI API.

## Run locally

1. Install [Python 3.10+](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download).
2. Open a terminal and download a small model:
   ```bash
   ollama pull llama3.2:1b
   ```
3. In a terminal, go to the folder containing this project and install the app dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   python -m uvicorn server:app --host 127.0.0.1 --port 8000
   ```
5. Open **http://127.0.0.1:8000** in your browser. Keep Ollama and the app terminal running while you chat.

Ollama usually starts in the background after installation. If the app says it cannot reach the model, start Ollama from its app or run `ollama serve` in another terminal. If your computer struggles with the model, try a smaller model available from Ollama.

## Customize

Optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `AI_NAME` | `BENAI1` | Name shown in the chat |
| `SYSTEM_PROMPT` | Friendly, concise assistant prompt | Instructions for the model |
| `MODEL_NAME` | `llama3.2:1b` | Ollama model name |
| `MODEL_URL` | `http://localhost:11434/v1` | OpenAI-compatible Ollama endpoint |
| `MODEL_KEY` | empty | Only set if your model server requires a key |
| `RATE_LIMIT` | `20` | Requests per minute per visitor |

Example on macOS/Linux:
```bash
AI_NAME="BENAI1" python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

PowerShell:
```powershell
$env:AI_NAME="BENAI1"
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

## Important

- This app runs the model on your computer, so replies may be slow depending on your hardware.
- GitHub Pages can host the static page, but it cannot run this Python server or Ollama. Use the local URL above to chat with the model.
- Keep the server bound to `127.0.0.1` for local-only use. Do not expose it to the internet without adding appropriate authentication and security.
- Chats are not saved. Check the model's license before using it commercially.
