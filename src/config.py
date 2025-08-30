"""
Configuration and Constants for RddtSlayer
"""

import os
import sys
import logging
from pathlib import Path

# Version info
VERSION = "2.0"
USER_AGENT = f"RddtSlayer/{VERSION} (Script for personal use)"

# File paths
SUBREDDITS_FILE = "subreddits.txt"
CACHE_DIR = Path("cache")
DOWNLOADS_DIR = Path("downloads")
LOG_FILE = CACHE_DIR / "rddtslayer.log"
TRACKER_FILE = CACHE_DIR / "downloadTracker.txt"

# Download limits
MAX_FILE_SIZE_MB = 150
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# Rate limiting (in seconds)
DELAY_BETWEEN_VIDEOS = 10
DELAY_BETWEEN_SUBREDDITS = 10
DELAY_BETWEEN_API_CALLS = 3
BASE_RETRY_DELAY = 120  # 2 minutes
MAX_RETRIES = 3

# Reddit API settings
REDDIT_BASE_URL = "https://www.reddit.com"
DEFAULT_POSTS_LIMIT = 100
DEFAULT_TIME_FILTER = 'day'

# External domains to skip
EXTERNAL_DOMAINS = [
    'youtube.com', 'youtu.be', 'streamable.com', 'vimeo.com', 
    'dailymotion.com', 'gfycat.com', 'redgifs.com', 'imgur.com'
]

# Video file extensions
VIDEO_EXTENSIONS = ['.mp4', '.webm', '.mov', '.avi', '.mkv', '.flv', '.m4v', '.gif']

# Default subreddits
DEFAULT_SUBREDDITS = [
    "funny", "aww", "gifs", "videos", "interestingasfuck",
    "nextfuckinglevel", "publicfreakout", "oddlysatisfying",
    "mademesmile", "wholesomememes"
]

def setup_logging():
    """Configure logging to file only"""
    # Ensure cache directory exists
    CACHE_DIR.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8')
        ]
    )
    return logging.getLogger(__name__)

def ensure_directories():
    """Create necessary directories"""
    CACHE_DIR.mkdir(exist_ok=True)
    DOWNLOADS_DIR.mkdir(exist_ok=True)
