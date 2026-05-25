import os

import streamlit as st

from tweet_deleter.config import SettingsError, load_settings
from tweet_deleter.state.session import Session
from tweet_deleter.ui.login import render_login, restore_session
from tweet_deleter.ui.tweets import render_tweets


def main():
    st.set_page_config(page_title="Tweet Deleter", page_icon="🗑️", layout="centered")

    try:
        settings = load_settings()
    except SettingsError as error:
        st.error(str(error))
        st.stop()

    # oauthlib rejects oauth 2 over plain http, allow it only for a local http callback.
    if settings.redirect_uri.startswith("http://"):
        os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

    session = Session()

    # restore a previous login from the persisted token so a refresh does not force a new login.
    if not session.is_authenticated():
        restore_session(settings, session)

    if not session.is_authenticated():
        render_login(settings, session)
        return

    render_tweets(settings, session)


main()
