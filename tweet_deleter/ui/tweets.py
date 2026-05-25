import math
import time

import streamlit as st
import tweepy

from tweet_deleter.services.tweet_service import TweetService
from tweet_deleter.state.token_store import TokenStore
from tweet_deleter.twitter.client import TwitterClient
from tweet_deleter.ui.components import format_tweet_meta, kind_badge, render_flash

# account-level errors that abort a bulk operation, since every further call would fail too.
_FATAL_STATUS = {401, 402, 403, 429}


def render_tweets(settings, session):
    service = _build_service(settings, session)

    _render_header(session)
    render_flash(session)
    _render_search(session)

    _load_page_if_needed(session, service)

    page = session.current_page

    if page is None:
        return

    if not page.tweets:
        st.info("No tweets found for the current view.")
        _render_pagination(session)
        return

    selected = _selected_ids(page.tweets)

    _render_toolbar(session, service, page.tweets, selected)
    _render_tweet_list(session, service, page.tweets)
    _render_pagination(session)


def _build_service(settings, session):
    client = TwitterClient(session.access_token, settings.bearer_token)

    return TweetService(client, session.account)


def _render_header(session):
    account = session.account

    col_info, col_logout = st.columns([4, 1], vertical_alignment="center")

    with col_info:
        st.markdown(f"Signed in as **@{account.username}**")

    with col_logout:
        if st.button("Logout", use_container_width=True):
            TokenStore.clear()
            session.logout()
            st.rerun()

    st.divider()


def _render_search(session):
    with st.form("search_form"):
        query = st.text_input("Search your tweets", value=session.search_query, placeholder="Type words to filter, or leave empty to list all")
        submitted = st.form_submit_button("Search", use_container_width=True)

    if submitted:
        session.apply_search(query.strip())
        st.rerun()


def _load_page_if_needed(session, service):
    if not session.needs_reload():
        return

    # each page is one cursor-based request of up to 100 tweets.
    with st.spinner("Loading your tweets…"):
        try:
            page = service.fetch_page(session.search_query, session.current_token())
        except tweepy.TweepyException as error:
            st.error(_api_error_message(error) or f"Could not load tweets: {error}")
            return

    session.set_current_page(page)


def _render_toolbar(session, service, tweets, selected):
    col_status, col_all, col_clear, col_delete = st.columns([3, 1, 1, 2], vertical_alignment="center")

    with col_status:
        st.caption(_page_summary(session, tweets, len(selected)))

    with col_all:
        st.button("Select all", use_container_width=True, on_click=_select_all, args=(tweets,))

    with col_clear:
        st.button("Clear", use_container_width=True, on_click=_clear_all, args=(tweets,))

    with col_delete:
        if st.button(f"Delete selected ({len(selected)})", type="primary", use_container_width=True, disabled=not selected):
            _delete_selected(session, service, selected)


def _render_tweet_list(session, service, tweets):
    for tweet in tweets:
        with st.container(border=True):
            col_select, col_body, col_delete = st.columns([1, 10, 2], vertical_alignment="center")

            with col_select:
                st.checkbox("Select this tweet", key=_checkbox_key(tweet.id), label_visibility="collapsed")

            with col_body:
                st.markdown(kind_badge(tweet.kind))
                st.write(tweet.text)
                st.caption(format_tweet_meta(tweet))

            with col_delete:
                if st.button("Delete", key=_delete_key(tweet.id), use_container_width=True):
                    _delete_one(session, service, tweet.id)


def _render_pagination(session):
    col_prev, col_label, col_next = st.columns([1, 2, 1], vertical_alignment="center")

    with col_prev:
        st.button("← Previous", use_container_width=True, disabled=not session.has_previous(), on_click=session.go_previous)

    with col_label:
        st.markdown(f"<p style='text-align:center;margin:0'>Page {session.page_index + 1}</p>", unsafe_allow_html=True)

    with col_next:
        st.button("Next →", use_container_width=True, disabled=not session.has_next(), on_click=session.go_next)


def _delete_one(session, service, tweet_id):
    try:
        deleted = service.delete(tweet_id)
    except tweepy.TweepyException as error:
        session.set_flash("error", _api_error_message(error) or f"Could not delete tweet: {error}")
        st.rerun()
        return

    if deleted:
        session.set_flash("success", "Tweet deleted.")
    else:
        session.set_flash("error", "Tweet could not be deleted.")

    session.mark_reload()
    st.rerun()


def _delete_selected(session, service, selected):
    progress = st.progress(0.0, text="Deleting selected tweets…")
    total = len(selected)

    deleted, failed, fatal_error = _delete_with_progress(service, selected, progress, total)

    # the deleted ones are gone, so refresh the page regardless of how the batch ended.
    session.mark_reload()

    if fatal_error is not None:
        reason = _api_error_message(fatal_error) or str(fatal_error)
        session.set_flash("warning", f"Deleted {len(deleted)} tweets, then stopped. {reason}")
    elif failed:
        session.set_flash("warning", f"Deleted {len(deleted)} tweets, {len(failed)} could not be deleted.")
    else:
        session.set_flash("success", f"Deleted {len(deleted)} tweets.")

    st.rerun()


def _delete_with_progress(service, selected, progress, total):
    deleted = []
    failed = []
    fatal_error = None

    for index, tweet_id in enumerate(selected, start=1):
        try:
            if service.delete(tweet_id):
                deleted.append(tweet_id)
            else:
                failed.append(tweet_id)
        except tweepy.TweepyException as error:
            # account-level errors abort the batch, anything else just skips that tweet.
            if _status_code(error) in _FATAL_STATUS:
                fatal_error = error
                break

            failed.append(tweet_id)

        progress.progress(index / total, text=f"Deleting selected tweets… ({index}/{total})")

    return deleted, failed, fatal_error


def _rate_limit_hint(error):
    reset = _reset_seconds(error)

    if reset is None:
        return " Wait a bit and try again."

    return f" Try again in about {math.ceil(reset / 60)} min."


def _reset_seconds(error):
    response = getattr(error, "response", None)

    if response is None:
        return None

    reset = response.headers.get("x-rate-limit-reset")

    if reset is None:
        return None

    return max(0, int(reset) - int(time.time()))


def _api_error_message(error):
    status = _status_code(error)

    if status == 401:
        return "Your X session is no longer valid. Log out and sign in again."

    if status == 402:
        return "Your X API project is out of credits. Check your plan and usage in the X Developer Portal."

    if status == 403:
        return "Your X API project is not entitled to this request (full-archive search needs Pro or Enterprise access)."

    if status == 429:
        return f"X rate limit reached.{_rate_limit_hint(error)}"

    return None


def _status_code(error):
    response = getattr(error, "response", None)

    return response.status_code if response is not None else None


def _page_summary(session, tweets, selected_count):
    suffix = " · more pages available" if session.has_next() else ""

    return f"Page {session.page_index + 1} · {len(tweets)} tweets · {selected_count} selected{suffix}"


def _selected_ids(tweets):
    return [tweet.id for tweet in tweets if st.session_state.get(_checkbox_key(tweet.id), False)]


def _select_all(tweets):
    for tweet in tweets:
        st.session_state[_checkbox_key(tweet.id)] = True


def _clear_all(tweets):
    for tweet in tweets:
        st.session_state[_checkbox_key(tweet.id)] = False


def _checkbox_key(tweet_id):
    return f"select::{tweet_id}"


def _delete_key(tweet_id):
    return f"delete::{tweet_id}"
