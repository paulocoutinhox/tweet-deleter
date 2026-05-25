import streamlit as st

_FLASH_RENDERERS = {"success": st.success, "error": st.error, "warning": st.warning, "info": st.info}

_KIND_BADGES = {"post": ":green-background[Post]", "reply": ":blue-background[Reply]", "retweet": ":violet-background[Retweet]", "quote": ":orange-background[Quote]"}


def kind_badge(kind):
    return _KIND_BADGES[kind]


def render_flash(session):
    flash = session.pop_flash()

    if flash is None:
        return

    level, text = flash
    _FLASH_RENDERERS[level](text)


def format_tweet_meta(tweet):
    parts = []

    if tweet.created_at is not None:
        parts.append(tweet.created_at.strftime("%b %d, %Y · %H:%M"))

    parts.append(f"♥ {tweet.like_count}")
    parts.append(f"↻ {tweet.retweet_count}")
    parts.append(f"💬 {tweet.reply_count}")

    return "    ".join(parts)
