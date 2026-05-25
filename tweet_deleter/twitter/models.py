from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class Account:
    id: str
    username: str
    name: str


@dataclass(frozen=True)
class Tweet:
    id: str
    text: str
    kind: str
    created_at: Optional[datetime]
    like_count: int
    retweet_count: int
    reply_count: int


@dataclass(frozen=True)
class TweetPage:
    tweets: list[Tweet]
    next_token: Optional[str]
