"""
Main Reddit Video Downloader class that orchestrates the entire process
"""

import os
import re
import time
import logging
from pathlib import Path
from config import (
    DEFAULT_SUBREDDITS, SUBREDDITS_FILE, DOWNLOADS_DIR, 
    DELAY_BETWEEN_SUBREDDITS, DELAY_BETWEEN_VIDEOS, ensure_directories, setup_logging
)
from reddit_api import RedditAPI
from tracker import DownloadTracker
from downloader import VideoDownloader
from utils import (
    sanitize_for_log, print_info, print_error, print_header, 
    print_folder, print_warning, print_success
)

class RedditVideoDownloader:
    def __init__(self):
        """Initialize the Reddit Video Downloader"""
        # Setup logging and directories
        setup_logging()
        ensure_directories()
        
        # Initialize components
        self.reddit_api = RedditAPI()
        self.tracker = DownloadTracker()
        self.downloader = VideoDownloader(self.tracker)
        
        self.logger = logging.getLogger(__name__)
    
    def load_subreddits(self, file_path=SUBREDDITS_FILE):
        """Load subreddit names from text file"""
        if not os.path.exists(file_path):
            # Create default subreddits.txt if it doesn't exist
            with open(file_path, 'w') as f:
                f.write('\n'.join(DEFAULT_SUBREDDITS))
            self.logger.info(f"Created {file_path} with default subreddits")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                subreddits = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            self.logger.info(f"Loaded {len(subreddits)} subreddits from {file_path}")
            print_info(f"Loaded {len(subreddits)} subreddits from {file_path}")
            return subreddits
        except Exception as e:
            self.logger.error(f"Error reading {file_path}: {e}")
            print_error(f"Error reading {file_path}: {e}")
            return []
    
    def create_subreddit_directory(self, subreddit_name):
        """Create directory for subreddit if it doesn't exist"""
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', subreddit_name)
        dir_path = DOWNLOADS_DIR / safe_name
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path
    
    def process_subreddit(self, subreddit_name, limit=100, time_filter='day'):
        """Process a single subreddit and download videos"""
        try:
            self.logger.info(f"Processing subreddit: r/{subreddit_name}")
            print_header(f"Processing r/{subreddit_name}")
            output_dir = self.create_subreddit_directory(subreddit_name)
            print_folder(f"Saving to: downloads/{subreddit_name}/")
            
            downloaded_count = 0
            processed_count = 0
            skipped_count = 0
            
            posts = self.reddit_api.get_subreddit_posts(subreddit_name, limit=limit, time_filter=time_filter)
            
            for post_data in posts:
                processed_count += 1
                
                if not self.reddit_api.is_video_post(post_data):
                    continue
                
                title = post_data.get('title', 'untitled')
                post_id = post_data.get('id', 'unknown')
                
                # Check if already downloaded
                if self.tracker.is_already_downloaded(post_id):
                    skipped_count += 1
                    print_warning(f"Skipped (already downloaded): {title[:40]}...")
                    self.logger.info(f"Skipped already downloaded post: {post_id}")
                    continue
                
                self.logger.info(f"Processing: {sanitize_for_log(title[:50])}... (ID: {post_id})")
                
                success = False
                
                if post_data.get('is_video', False):
                    # Reddit hosted video
                    success = self.downloader.download_reddit_video(post_data, output_dir, title, post_id)
                else:
                    # Check if it's a v.redd.it link or other Reddit-hosted content
                    url = post_data.get('url', '')
                    if not url:
                        self.logger.debug(f"No video URL found for post: {title[:30]}")
                        continue
                    
                    # Only process v.redd.it URLs (Reddit hosted videos)
                    if 'v.redd.it' in url:
                        video_dir = self.downloader.create_video_directory(output_dir, title)
                        success = self.downloader.download_video(url, video_dir, title, post_id)
                        if success:
                            print_folder(f"Saved to: {video_dir.name}/")
                    else:
                        # Skip external videos
                        self.logger.debug(f"Skipping external video: {url}")
                        continue
                
                if success:
                    downloaded_count += 1
                
                time.sleep(DELAY_BETWEEN_VIDEOS)  # Delay between downloads
            
            self.logger.info(f"Subreddit r/{subreddit_name}: {downloaded_count} videos downloaded, {skipped_count} skipped, out of {processed_count} posts processed")
            print_info(f"r/{subreddit_name} completed: {downloaded_count} new videos, {skipped_count} skipped")
            
        except Exception as e:
            self.logger.error(f"Error processing subreddit r/{subreddit_name}: {e}")
            print_error(f"Error processing r/{subreddit_name}: {e}")
    
    def run(self, subs_file=SUBREDDITS_FILE, limit_per_sub=100, time_filter='day'):
        """Main method to run the downloader"""
        self.logger.info("Starting RddtSlayer (JSON API)")
        
        subreddits = self.load_subreddits(subs_file)
        if not subreddits:
            self.logger.error("No subreddits to process")
            print_error("No subreddits to process")
            return
        
        total_start_time = time.time()
        for i, subreddit in enumerate(subreddits, 1):
            self.logger.info(f"Processing {i}/{len(subreddits)}: r/{subreddit}")
            print_info(f"Processing {i}/{len(subreddits)} subreddits...")
            self.process_subreddit(subreddit, limit=limit_per_sub, time_filter=time_filter)
            time.sleep(DELAY_BETWEEN_SUBREDDITS)  # Pause between subreddits
        
        total_time = time.time() - total_start_time
        self.logger.info(f"Completed processing all subreddits in {total_time:.2f} seconds")
        print_success(f"All downloads completed in {total_time:.1f} seconds!")
    
    def run_single_subreddit(self, subreddit, limit=100, time_filter='day'):
        """Run downloader for a single subreddit (interactive mode)"""
        self.logger.info(f"Starting RddtSlayer in interactive mode for r/{subreddit}")
        print_info(f"🎯 Interactive mode: Processing r/{subreddit}")
        
        total_start_time = time.time()
        self.process_subreddit(subreddit, limit=limit, time_filter=time_filter)
        
        total_time = time.time() - total_start_time
        self.logger.info(f"Completed processing r/{subreddit} in {total_time:.2f} seconds")
        print_success(f"Download completed in {total_time:.1f} seconds!")
