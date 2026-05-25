class TweetService:
    def __init__(self, client, account):
        self._client = client
        self._account = account

    def fetch_page(self, search_query, pagination_token):
        # a query restricts the search to the signed-in account, otherwise the full timeline is listed.
        if search_query:
            query = f"from:{self._account.username} {search_query}"
            return self._client.search(query, pagination_token)

        return self._client.user_tweets(self._account.id, pagination_token)

    def delete(self, tweet_id):
        return self._client.delete(tweet_id)
