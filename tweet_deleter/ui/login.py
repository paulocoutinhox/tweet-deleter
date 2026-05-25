import time
from urllib.parse import urlencode

import streamlit as st
import tweepy
from oauthlib.oauth2 import OAuth2Error

from tweet_deleter.state.token_store import TokenStore
from tweet_deleter.twitter.auth import AuthStore, TwitterAuth
from tweet_deleter.twitter.client import TwitterClient


def render_login(settings, session):
    params = st.query_params

    # the redirect from x carries the authorization code back to this screen.
    if "state" in params and "code" in params:
        _complete_login(settings, session, params)
        return

    _render_intro(settings)


def restore_session(settings, session):
    token = TokenStore.load()

    if token is None:
        return

    auth = TwitterAuth(settings.client_id, settings.client_secret, settings.redirect_uri)

    # refresh proactively when the stored access token is past its expiry.
    if _is_expired(token):
        token = _refresh(auth, token)

    account = _fetch_account(settings, token)

    # an invalid token gets one refresh attempt before asking for a new login.
    if account is None:
        token = _refresh(auth, token)
        account = _fetch_account(settings, token)

    if account is None:
        TokenStore.clear()
        return

    TokenStore.save(token)
    session.login(token, account)


def _render_intro(settings):
    st.title("🗑️ Tweet Deleter")
    st.write("Sign in with your X account to review your tweets and delete them in bulk or one by one.")

    auth = TwitterAuth(settings.client_id, settings.client_secret, settings.redirect_uri)
    url, state = auth.create_authorization()

    AuthStore.remember(state, auth)

    # target=_self keeps the oauth flow in the current tab instead of opening a new one.
    st.markdown(_login_button(url), unsafe_allow_html=True)


def _complete_login(settings, session, params):
    auth = AuthStore.take(params["state"])

    if auth is None:
        st.error("Login session expired. Please start again.")
        st.query_params.clear()
        st.button("Back to login")
        return

    authorization_response = f"{settings.redirect_uri}?{urlencode(dict(params))}"

    try:
        token = auth.exchange_code(authorization_response)
        account = TwitterClient(token["access_token"], settings.bearer_token).get_account()
    except (tweepy.TweepyException, OAuth2Error) as error:
        st.error(f"Login failed: {error}")
        st.query_params.clear()
        st.button("Back to login")
        return

    TokenStore.save(token)
    session.login(token, account)
    st.query_params.clear()
    st.rerun()


def _login_button(url):
    return f'<a href="{url}" target="_self" style="display:inline-block;padding:0.6rem 1.5rem;background-color:#1d9bf0;color:#ffffff;border-radius:9999px;font-weight:600;text-decoration:none">Login with X</a>'


def _is_expired(token):
    expires_at = token.get("expires_at")

    return expires_at is not None and time.time() >= expires_at - 30


def _refresh(auth, token):
    if token is None:
        return None

    refresh_token = token.get("refresh_token")

    if not refresh_token:
        return None

    try:
        return auth.refresh(refresh_token)
    except (tweepy.TweepyException, OAuth2Error):
        return None


def _fetch_account(settings, token):
    if token is None:
        return None

    try:
        return TwitterClient(token["access_token"], settings.bearer_token).get_account()
    except tweepy.TweepyException:
        return None
