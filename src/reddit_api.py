"""
Reddit API client for fetching posts
"""

import time
import requests
from urllib.parse import urlparse
from config import (
    REDDIT_BASE_URL, USER_AGENT, DELAY_BETWEEN_API_CALLS,
    EXTERNAL_DOMAINS, VIDEO_EXTENSIONS
)
from utils import sanitize_for_log, print_info, print_warning
import logging

logger = logging.getLogger(__name__)

class RedditAPI:
    def __init__(self):
        """Initialize Reddit API client"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': USER_AGENT
        })
        logger.info("Reddit JSON API initialized successfully")
        print_info("Reddit JSON API initialized successfully")
    
    def get_subreddit_posts(self, subreddit_name, limit=100, time_filter='day'):
        """Get top posts from a subreddit using Reddit's public JSON API"""
        posts = []
        after = None
        fetched = 0
        
        while fetched < limit:
            try:
                url = f"{REDDIT_BASE_URL}/r/{subreddit_name}/top/.json"
                params = {
                    't': time_filter,
                    'limit': min(100, limit - fetched),
                    'raw_json': 1
                }
                
                if after:
                    params['after'] = after
                
                logger.info(f"Fetching posts from r/{subreddit_name} (fetched: {fetched}/{limit})")
                
                response = self.session.get(url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                if 'data' not in data or 'children' not in data['data']:
                    logger.warning(f"No data found for r/{subreddit_name}")
                    break
                
                children = data['data']['children']
                if not children:
                    logger.info(f"No more posts available for r/{subreddit_name}")
                    break
                
                for child in children:
                    post_data = child['data']
                    posts.append(post_data)
                    fetched += 1
                    if fetched >= limit:
                        break
                
                after = data['data'].get('after')
                if not after:
                    logger.info(f"Reached end of posts for r/{subreddit_name}")
                    break
                
                time.sleep(DELAY_BETWEEN_API_CALLS)  # Respectful to Reddit's servers
                
            except Exception as e:
                logger.error(f"Error fetching posts from r/{subreddit_name}: {e}")
                break
        
        logger.info(f"Fetched {len(posts)} posts from r/{subreddit_name}")
        return posts
    
    def is_video_post(self, post_data):
        """Check if the post contains video content (Reddit-hosted only, no external links)"""
        
        # Only allow Reddit hosted videos
        if post_data.get('is_video', False):
            return True
        
        # Check if it's a reddit gallery with videos
        if post_data.get('is_gallery', False):
            media_metadata = post_data.get('media_metadata', {})
            for item in media_metadata.values():
                if item.get('e') == 'RedditVideo':
                    return True
        
        # Check media field for Reddit videos
        media = post_data.get('media')
        if media and 'reddit_video' in media:
            return True
        
        secure_media = post_data.get('secure_media')
        if secure_media and 'reddit_video' in secure_media:
            return True
        
        # Check URL for Reddit-hosted video content only
        url = post_data.get('url', '')
        if url:
            # Only allow v.redd.it (Reddit's video hosting)
            if 'v.redd.it' in url:
                return True
            
            # Skip all external domains
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.lower().replace('www.', '')
            
            if any(external_domain in domain for external_domain in EXTERNAL_DOMAINS):
                return False  # Skip all external video sites
            
            # Skip direct video file links from external sites
            if url.lower().endswith(tuple(VIDEO_EXTENSIONS)):
                return False  # Skip direct video files from external sources
        
        return False
