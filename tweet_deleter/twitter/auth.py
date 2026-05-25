from urllib.parse import parse_qs, urlparse

import tweepy


class _XOAuth2UserHandler(tweepy.OAuth2UserHandler):
    # the consent screen must run on x.com so the x.com login session is recognized and the flow does not loop.
    _AUTHORIZE_URL = "https://x.com/i/oauth2/authorize"

    def get_authorization_url(self):
        authorization_url, _ = self.authorization_url(self._AUTHORIZE_URL, code_challenge=self._client.create_code_challenge(self._client.create_code_verifier(128), "S256"), code_challenge_method="S256")

        return authorization_url


class TwitterAuth:
    SCOPES = ["tweet.read", "tweet.write", "users.read", "offline.access"]
    _TOKEN_URL = "https://api.twitter.com/2/oauth2/token"

    def __init__(self, client_id, client_secret, redirect_uri):
        self._handler = _XOAuth2UserHandler(client_id=client_id, redirect_uri=redirect_uri, scope=self.SCOPES, client_secret=client_secret)

    def create_authorization(self):
        url = self._handler.get_authorization_url()

        # the state round-trips through the redirect and is used to recover this handler.
        state = parse_qs(urlparse(url).query)["state"][0]

        return url, state

    def exchange_code(self, authorization_response):
        return self._handler.fetch_token(authorization_response)

    def refresh(self, refresh_token):
        return self._handler.refresh_token(self._TOKEN_URL, refresh_token=refresh_token, auth=self._handler.auth)


class AuthStore:
    """Keeps pending authorizations in the server process so the PKCE verifier survives the redirect."""

    _pending = {}

    @classmethod
    def remember(cls, state, auth):
        cls._pending[state] = auth

    @classmethod
    def take(cls, state):
        return cls._pending.pop(state, None)
