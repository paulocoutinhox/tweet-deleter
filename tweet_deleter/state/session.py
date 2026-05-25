import streamlit as st


class Session:
    def __init__(self):
        st.session_state.setdefault("token", None)
        st.session_state.setdefault("account", None)
        st.session_state.setdefault("search_query", "")
        st.session_state.setdefault("token_history", [None])
        st.session_state.setdefault("page_index", 0)
        st.session_state.setdefault("current_page", None)
        st.session_state.setdefault("needs_reload", True)
        st.session_state.setdefault("flash", None)

    def is_authenticated(self):
        return st.session_state["token"] is not None

    @property
    def access_token(self):
        token = st.session_state["token"]

        return token["access_token"] if token else None

    @property
    def account(self):
        return st.session_state["account"]

    def login(self, token, account):
        st.session_state["token"] = token
        st.session_state["account"] = account
        self._reset_browsing("")

    def logout(self):
        st.session_state["token"] = None
        st.session_state["account"] = None
        self._reset_browsing("")

    @property
    def search_query(self):
        return st.session_state["search_query"]

    def apply_search(self, query):
        self._reset_browsing(query)

    def current_token(self):
        return st.session_state["token_history"][st.session_state["page_index"]]

    @property
    def current_page(self):
        return st.session_state["current_page"]

    def set_current_page(self, page):
        st.session_state["current_page"] = page
        st.session_state["needs_reload"] = False

    def needs_reload(self):
        return st.session_state["needs_reload"]

    def mark_reload(self):
        st.session_state["needs_reload"] = True

    @property
    def page_index(self):
        return st.session_state["page_index"]

    def has_previous(self):
        return st.session_state["page_index"] > 0

    def has_next(self):
        page = st.session_state["current_page"]

        return page is not None and page.next_token is not None

    def go_next(self):
        page = st.session_state["current_page"]

        if page is None or page.next_token is None:
            return

        # remember the cursor for the next page so previous navigation can return to it.
        history = st.session_state["token_history"]
        next_index = st.session_state["page_index"] + 1

        if next_index == len(history):
            history.append(page.next_token)

        st.session_state["page_index"] = next_index
        self.mark_reload()

    def go_previous(self):
        if st.session_state["page_index"] == 0:
            return

        st.session_state["page_index"] -= 1
        self.mark_reload()

    def set_flash(self, level, text):
        st.session_state["flash"] = (level, text)

    def pop_flash(self):
        flash = st.session_state["flash"]
        st.session_state["flash"] = None

        return flash

    def _reset_browsing(self, query):
        st.session_state["search_query"] = query
        st.session_state["token_history"] = [None]
        st.session_state["page_index"] = 0
        st.session_state["current_page"] = None
        st.session_state["needs_reload"] = True
        st.session_state["flash"] = None
