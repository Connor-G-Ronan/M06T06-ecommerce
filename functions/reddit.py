"""Helper function for fetching Reddit posts."""

import logging
import requests

logger = logging.getLogger(__name__)


def get_reddit_posts(subreddit="python"):
    """Fetch top posts from a subreddit's JSON feed."""
    url = f"https://www.reddit.com/r/{subreddit}/.json"
    headers = {"User-Agent": "DjangoEcommerceApp/1.0"}

    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code != 200:
            logger.warning('Reddit API returned %s', response.status_code)
            return []
        data = response.json()
        posts = []
        for item in data["data"]["children"]:
            post = item["data"]
            posts.append({"title": post["title"], "author": post["author"], "url": post["url"]})
        return posts
    except Exception as exc:
        logger.exception('Error fetching Reddit posts: %s', exc)
        return []
