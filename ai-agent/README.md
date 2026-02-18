# AI Agent – Chats, Gems, Gemini, WhatsApp & Discord

An AI agent with **multiple chats** (create, rename, delete), **Gems** (custom personas for specific tasks), and **Gemini** models. Send messages over **WhatsApp** and **Discord** and **schedule daily messages**. Deploy for free on Render or Railway.

**To have messages send even when your computer is off**, run this app on a **cloud server**. The scheduler runs in the background and uses stored schedules.

---

## Quick start

1. **Clone/copy this folder** and go into it:
   ```bash
   cd ai-agent
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   venv\Scripts\activate    # Windows
   pip install -r requirements.txt
   ```

3. **Configure environment variables**  
   Copy `.env.example` to `.env` and fill in your keys:
   ```bash
   copy .env.example .env
   ```
   - **GEMINI_API_KEY** – From [Google AI Studio](https://aistudio.google.com/apikey)
   - **DISCORD_BOT_TOKEN** – From [Discord Developer Portal](https://discord.com/developers/applications) (create a bot, copy token)
   - **WhatsApp** – Use [Twilio](https://www.twilio.com/console): set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM` (e.g. `whatsapp:+14155238886` for sandbox)

4. **Run the server:**
   ```bash
   python main.py
   ```
   API: **http://localhost:8000**  
   Docs: **http://localhost:8000/docs**

---

## Features

- **Chats** – Create, rename, and delete conversation threads. Each chat keeps its own history.
- **Gems** – Like Gemini’s Gems: create custom personas (e.g. “Code Helper”, “Writer”) with a system instruction so the AI is tuned for that task only. Assign a Gem to any chat.
- **Models** – Switch between Gemini 2.5 Pro, 2.5 Flash, and others from the header.
- **API** – Discord, WhatsApp, and scheduled daily messages via `/docs`.

## API overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/chats` | List chats, create chat (body: `name`, `gem_id`) |
| GET/PATCH/DELETE | `/chats/{id}` | Get, rename/set gem, or delete a chat |
| GET/POST | `/gems` | List Gems, create Gem (body: `name`, `system_instruction`) |
| GET/PATCH/DELETE | `/gems/{id}` | Get, update, or delete a Gem |
| POST | `/chat` | Send message (body: `message`, optional `chat_id`, `gem_id`) |
| GET/POST | `/models`, `/model` | List/set Gemini model |
| POST | `/send/discord`, `/send/whatsapp` | Send a message |
| GET/POST/DELETE/PATCH | `/schedules` | List, add, delete, or enable/disable scheduled messages |

---

## Changing the Gemini model

- **GET /models** – Returns `models` (list of names) and `current`.
- **POST /model** – Body: `{"model": "gemini-2.5-pro"}` or `"gemini-2.5-flash"`, etc.  
  Supported names include: `gemini-2.5-pro`, `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-2.0-flash`, `gemini-1.5-pro`, `gemini-1.5-flash`.

---

## Scheduling daily messages

Schedules are stored in `data/schedules.json` and persist across restarts.

**Example – send a Discord DM every day at 14:30 UTC:**

```json
POST /schedules
{
  "platform": "discord",
  "target": "123456789012345678",
  "time_utc": "14:30",
  "message_template": "",
  "use_ai": true
}
```

- **target**: Discord user ID (right‑click user → Copy ID, with Developer Mode on), or for WhatsApp the phone number in E.164 (e.g. `+1234567890`).
- **time_utc**: Time in UTC, format `HH:MM`.
- **message_template**: Optional. If empty and `use_ai` is true, the AI generates a short daily message; if you set text here, you can still set `use_ai: true` to let the AI rephrase it.
- **use_ai**: If true, Gemini is used to generate or rephrase the message.

The scheduler runs every minute and sends only when the current UTC time matches `time_utc`.

---

## Deploy for free

### Fastest option: Render only (~5 min, one URL, auto-deploy on push)

One service, one URL for both the chat UI and the API. Push to GitHub → Render deploys. Easiest and best result.

1. **Push this project to GitHub** (create a repo, push the `ai-agent` folder).
2. Go to **[render.com](https://render.com)** → Sign up (free) → **New** → **Web Service**.
3. **Connect your GitHub repo** and select the repo. If the app is in a subfolder, set **Root Directory** to `ai-agent`; otherwise leave it blank.
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. **Environment** → **Add Environment Variable** → **Key:** `GEMINI_API_KEY`, **Value:** your key from [Google AI Studio](https://aistudio.google.com/apikey). Add Discord/Twilio vars later if you need them.
6. Click **Create Web Service**. Wait 2–3 minutes. Your app is live at `https://<your-service>.onrender.com` — open that URL to use the chat.
7. **Auto-deploy:** Every push to the connected branch on GitHub triggers a new deploy (already on by default).

**Note:** Free tier spins down after ~15 min of no traffic; the first visit after that may take 30–60 seconds to wake up.

---

### Other options

**Railway** – Same idea: one service, connect GitHub, set `GEMINI_API_KEY`, start command `uvicorn main:app --host 0.0.0.0 --port $PORT`. Auto-deploy on push.

**Netlify + Render** – Use Netlify for the frontend and Render for the API (two URLs, more setup). See Option C below if you need it.

### Railway (alternative to Render)

1. Push to **GitHub**, then go to [railway.app](https://railway.app) → **Start a New Project** → **Deploy from GitHub repo**.
2. Select your repo. Set **Start Command** to: `uvicorn main:app --host 0.0.0.0 --port $PORT`
3. In **Variables**, add **GEMINI_API_KEY** (and others as needed).
4. **Settings** → **Generate Domain** to get a public URL.

### Netlify (frontend) + Render (backend)

Netlify doesn’t run long-lived Python servers, so the **backend** stays on Render (or Railway) and the **frontend** (chat UI) is hosted on Netlify. Both can **auto-deploy when you push to GitHub**.

**1. Backend on Render (auto-deploy)**  
- Push your repo to **GitHub**.  
- [Render](https://render.com) → **New** → **Web Service** → connect the repo.  
- **Root Directory:** `ai-agent` (if the app lives in an `ai-agent` folder).  
- **Build:** `pip install -r requirements.txt`  
- **Start:** `uvicorn main:app --host 0.0.0.0 --port $PORT`  
- Add **GEMINI_API_KEY** (and any other env vars) in **Environment**.  
- Deploy. Copy your backend URL (e.g. `https://ai-agent-xxxx.onrender.com`).  
- **Settings** → **Build & Deploy** → **Auto-Deploy**: set to **Yes** so every push to the connected branch deploys.

**2. Frontend on Netlify (auto-deploy)**  
- [Netlify](https://netlify.com) → **Add new site** → **Import an existing project** → connect the **same GitHub repo**.  
- **Base directory:** `ai-agent` (if the app is in that folder).  
- **Build command:** `sh netlify-build.sh`  
- **Publish directory:** `dist`  
- **Environment variables** → **Add variable** → **Key:** `BACKEND_URL`, **Value:** your Render backend URL (e.g. `https://ai-agent-xxxx.onrender.com`) – no trailing slash.  
- Deploy. Netlify will give you a URL (e.g. `https://your-site.netlify.app`).  
- **Site settings** → **Build & deploy** → **Continuous deployment**: on. Every push to the repo will rebuild and deploy the frontend.

**Result:** When you push changes to GitHub, Render redeploys the API and Netlify redeploys the UI. You open the Netlify URL to use the app; the UI talks to the Render backend using `BACKEND_URL`.

### Running 24/7 (when your PC is off)

Deploy using Render or Railway above. Set all env vars on the host. Schedules and data in `data/` persist until the instance is recreated; for long-term persistence on free tiers, consider re-creating schedules via the API after deploy.

---

## Security note

**Do not commit your `.env` or real API keys to git.** The key you shared should be rotated (revoke it in Google AI Studio and create a new one) since it was exposed. Use `.env` only locally and set secrets in your cloud provider’s environment.

---

## Project layout

```
ai-agent/
  main.py           # FastAPI app and routes
  config.py         # Settings from env
  gemini_client.py  # Gemini API + model selection + chat history
  chats_store.py    # Chats (create, rename, delete, messages)
  gems_store.py     # Gems (custom personas / system instructions)
  discord_client.py # Discord DMs
  whatsapp_client.py# WhatsApp via Twilio
  scheduler.py      # Daily message scheduler
  scheduler_store.py# Persistent schedules
  data/             # chats.json, gems.json, schedules.json
  index.html        # Chat UI with sidebar, Gems, model selector
  Procfile          # For Render/Railway (uvicorn)
  render.yaml       # Optional Render blueprint
  requirements.txt
  .env.example
  README.md
```
