<p align="center">
    <img width="240" src="extras/images/logo.png" alt="Tweet Deleter Logo">
</p>

# Tweet Deleter

[![Build](https://github.com/paulocoutinhox/tweet-deleter/actions/workflows/build.yml/badge.svg)](https://github.com/paulocoutinhox/tweet-deleter/actions/workflows/build.yml)

A simple **Streamlit** application to sign in with your **X (Twitter)** account, list your tweets (optionally filtered by a search term), select the ones you want, and delete them — in bulk or individually.

## ✨ Features

- **Login with X** – OAuth 2.0 (PKCE) sign-in directly from the app 🔐
- **List or search** – browse your full timeline or filter your tweets by text 🔎
- **Bulk selection** – checkboxes with *Select all* / *Clear* on the current page ☑️
- **Bulk delete** – remove every selected tweet with a live progress bar 🧨
- **Individual delete** – a dedicated button on each tweet 🎯
- **Pagination** – 100 tweets per page with cursor-based navigation 📄

## Requirements

- **Python** 3.12
- An **X (Twitter) developer account** with an App configured for OAuth 2.0 (see below)

## 🔑 X Developer Credentials

The app reads four values from the environment. You obtain them from the [X Developer Portal](https://developer.x.com):

1. Open **Developer Portal → Apps** and create (or select) an **App** inside a Project.
2. Open the App's **User authentication settings → Set up**:
   - **App permissions:** *Read and write* (required to delete tweets).
   - **Type of App:** *Web App, Automated App or Bot* (a confidential client, so it has a client secret).
   - **Callback URI / Redirect URL:** `http://localhost:8501`.
   - **Website URL:** any valid URL.
   - Save.
3. Open the **Keys and tokens** tab and copy:
   - **OAuth 2.0 Client ID** → `TWITTER_CLIENT_ID`
   - **OAuth 2.0 Client Secret** → `TWITTER_CLIENT_SECRET`
   - **Bearer Token** → `TWITTER_BEARER_TOKEN`

The app requests the scopes `tweet.read`, `tweet.write`, `users.read`, and `offline.access`.

> **Note:** Listing your timeline and deleting your own tweets work on the free tier. **Search uses the full-archive endpoint**, which requires **Pro or Enterprise** API access and consumes your project's credits.

## ⚙️ Configuration

Create a `.env` file in the project root (it is loaded automatically):

```dotenv
TWITTER_CLIENT_ID=your-client-id
TWITTER_CLIENT_SECRET=your-client-secret
TWITTER_REDIRECT_URI=http://localhost:8501
TWITTER_BEARER_TOKEN=your-bearer-token
```

| Variable | Description |
|----------|-------------|
| `TWITTER_CLIENT_ID` | OAuth 2.0 Client ID from the X App |
| `TWITTER_CLIENT_SECRET` | OAuth 2.0 Client Secret from the X App |
| `TWITTER_REDIRECT_URI` | Must match the Callback URI registered in the X App exactly |
| `TWITTER_BEARER_TOKEN` | App-only Bearer Token, used by the full-archive search |

## 🚀 Getting Started

1. **Install dependencies** (creates `.venv` and installs `requirements.txt`):

```bash
make install
```

2. **Configure** your `.env` file as described above.

3. **Run the app:**

```bash
make run
```

The app opens at `http://localhost:8501`. Click **Login with X**, authorize the app, and you are redirected back signed in.

> Always launch with `make run` (`streamlit run app.py`). Running `python app.py` will not work, because Streamlit needs its own runtime.

## 🧰 Makefile Targets

| Target | Description |
|--------|-------------|
| `make help` | Show the available targets |
| `make install` | Create the virtual environment and install dependencies |
| `make run` | Start the Streamlit app |
| `make freeze` | Pin the current dependency versions into `requirements.txt` |
| `make clean` | Remove the virtual environment and Python caches |

## 🏗️ Project Structure

- `app.py` — Streamlit entrypoint (config → auth gate → views)
- `tweet_deleter/config.py` — loads and validates the environment settings
- `tweet_deleter/twitter/` — X API integration:
  - `models.py` — `Account`, `Tweet`, `TweetPage` data models
  - `auth.py` — OAuth 2.0 (PKCE) authorization handler
  - `client.py` — Tweepy v2 client mapping responses to models
- `tweet_deleter/services/tweet_service.py` — listing, searching, and deleting logic
- `tweet_deleter/state/session.py` — session state (auth, search, pagination, selection)
- `tweet_deleter/ui/` — Streamlit views (`login.py`, `tweets.py`, `components.py`)

## 🧠 How It Works

- **Authentication** uses OAuth 2.0 with PKCE. The pending authorization is kept in the server process keyed by the OAuth `state`, so the PKCE verifier survives the browser redirect.
- **Listing** uses the user timeline endpoint when the search box is empty; **search** uses the full-archive endpoint (app-only Bearer Token) scoped to `from:<you> <query>`, covering your whole history since 2006.
- **Pagination** is cursor-based, 100 tweets per page, with a token history so *Previous* and *Next* both work.
- **Deletion** runs per tweet, reporting a summary (including partial failures) after each operation.

## ☕ Buy Me a Coffee

<a href='https://ko-fi.com/A0A412XEV' target='_blank'><img height='36' style='border:0px;height:36px;' src='https://storage.ko-fi.com/cdn/kofi2.png?v=6' border='0' alt='Buy Me a Coffee at ko-fi.com' /></a>

## 📜 License

[MIT](http://opensource.org/licenses/MIT)

Copyright (c) 2026, Paulo Coutinho
