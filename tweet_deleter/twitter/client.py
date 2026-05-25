import tweepy

from tweet_deleter.twitter.models import Account, Tweet, TweetPage


class TwitterClient:
    _TWEET_FIELDS = ["created_at", "public_metrics", "referenced_tweets"]
    _PAGE_SIZE = 100
    _ARCHIVE_START = "2006-03-21T00:00:00Z"

    def __init__(self, access_token, bearer_token):
        self._user_api = tweepy.Client(access_token)
        self._app_api = tweepy.Client(bearer_token)

    def get_account(self):
        response = self._user_api.get_me(user_auth=False)
        data = response.data

        return Account(id=str(data.id), username=data.username, name=data.name)

    def user_tweets(self, user_id, pagination_token):
        response = self._user_api.get_users_tweets(user_id, max_results=self._PAGE_SIZE, pagination_token=pagination_token, tweet_fields=self._TWEET_FIELDS, user_auth=False)

        return self._to_page(response)

    def search(self, query, pagination_token):
        # full-archive search is app-only and needs an explicit start time, otherwise it only looks back 30 days.
        response = self._app_api.search_all_tweets(query, max_results=self._PAGE_SIZE, next_token=pagination_token, start_time=self._ARCHIVE_START, tweet_fields=self._TWEET_FIELDS)

        return self._to_page(response)

    def delete(self, tweet_id):
        response = self._user_api.delete_tweet(tweet_id, user_auth=False)

        return bool(response.data["deleted"])

    def _to_page(self, response):
        items = response.data or []
        meta = response.meta or {}

        tweets = [self._to_tweet(item) for item in items]

        return TweetPage(tweets=tweets, next_token=meta.get("next_token"))

    def _to_tweet(self, item):
        metrics = item.public_metrics or {}

        return Tweet(id=str(item.id), text=item.text, kind=self._kind(item), created_at=item.created_at, like_count=metrics.get("like_count", 0), retweet_count=metrics.get("retweet_count", 0), reply_count=metrics.get("reply_count", 0))

    def _kind(self, item):
        # referenced_tweets reveals whether the tweet is a reply, retweet or quote, otherwise it is an original post.
        types = {reference.type for reference in (item.referenced_tweets or [])}

        if "retweeted" in types:
            return "retweet"

        if "quoted" in types:
            return "quote"

        if "replied_to" in types:
            return "reply"

        return "post"
