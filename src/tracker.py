"""
Download tracking system to prevent duplicate downloads
"""

from pathlib import Path
from config import TRACKER_FILE
from utils import print_info, print_warning
import logging

logger = logging.getLogger(__name__)

class DownloadTracker:
    def __init__(self):
        """Initialize download tracker"""
        self.downloaded_post_ids = set()
        self.load_tracker()
    
    def load_tracker(self):
        """Load previously downloaded post IDs from tracker file"""
        try:
            if TRACKER_FILE.exists():
                with open(TRACKER_FILE, 'r', encoding='utf-8') as f:
                    self.downloaded_post_ids = set(line.strip() for line in f if line.strip())
                print_info(f"Loaded {len(self.downloaded_post_ids)} previously downloaded post IDs")
                logger.info(f"Loaded {len(self.downloaded_post_ids)} post IDs from tracker")
            else:
                print_info("No previous download history found, starting fresh")
        except Exception as e:
            print_warning(f"Error loading download tracker: {e}")
            logger.error(f"Error loading download tracker: {e}")
            self.downloaded_post_ids = set()
    
    def add_to_tracker(self, post_id):
        """Add a post ID to the download tracker"""
        try:
            self.downloaded_post_ids.add(post_id)
            # Ensure cache directory exists
            TRACKER_FILE.parent.mkdir(exist_ok=True)
            # Append to tracker file
            with open(TRACKER_FILE, 'a', encoding='utf-8') as f:
                f.write(f"{post_id}\n")
            logger.info(f"Added post ID {post_id} to tracker")
        except Exception as e:
            print_warning(f"Failed to update download tracker: {e}")
            logger.error(f"Failed to update download tracker: {e}")
    
    def is_already_downloaded(self, post_id):
        """Check if a post ID has already been downloaded"""
        return post_id in self.downloaded_post_ids
