"""
Video downloader using yt-dlp with comprehensive error handling and rate limiting
"""

import time
import os
import io
import contextlib
import yt_dlp
import requests
from pathlib import Path
from config import (
    MAX_FILE_SIZE_MB, MAX_FILE_SIZE_BYTES, BASE_RETRY_DELAY, 
    MAX_RETRIES, DELAY_BETWEEN_VIDEOS
)
from utils import (
    sanitize_filename, sanitize_for_log, print_success, 
    print_warning, print_progress, print_folder
)
import logging

logger = logging.getLogger(__name__)

class VideoDownloader:
    def __init__(self, tracker):
        """Initialize video downloader with tracker reference"""
        self.tracker = tracker
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def create_video_directory(self, subreddit_dir, title):
        """Create epoch-time directory for video with title.txt"""
        epoch_time = str(int(time.time()))
        video_dir = subreddit_dir / epoch_time
        video_dir.mkdir(exist_ok=True)
        
        # Create title.txt
        title_file = video_dir / "title.txt"
        with open(title_file, 'w', encoding='utf-8') as f:
            f.write(title)
        
        return video_dir
    
    def _check_file_size_limits(self, url):
        """Check file size before downloading using yt-dlp info extraction"""
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    # Check exact filesize
                    if 'filesize' in info and info['filesize'] and info['filesize'] > MAX_FILE_SIZE_BYTES:
                        file_size_mb = info['filesize'] / (1024 * 1024)
                        return False, f"too large: {file_size_mb:.1f}MB"
                    
                    # Check approximate filesize
                    if 'filesize_approx' in info and info['filesize_approx'] and info['filesize_approx'] > MAX_FILE_SIZE_BYTES:
                        file_size_mb = info['filesize_approx'] / (1024 * 1024)
                        return False, f"too large: ~{file_size_mb:.1f}MB"
                    
                    # Check duration-based estimate
                    if 'duration' in info and info['duration'] and info['duration'] > 9000:  # 150 minutes
                        duration_min = info['duration'] / 60
                        return False, f"too long: {duration_min:.1f}min"
                        
        except Exception as e:
            logger.debug(f"Could not check file size for {url}: {e}")
        
        return True, None
    
    def _get_ydl_options(self, video_dir, safe_title):
        """Get yt-dlp configuration options"""
        
        def progress_hook(d):
            """Monitor download progress and cancel if file gets too large"""
            if d['status'] == 'downloading':
                downloaded = d.get('downloaded_bytes', 0)
                if downloaded > MAX_FILE_SIZE_BYTES:
                    print_warning(f"Cancelling download (too large): {safe_title[:40]}...")
                    logger.info(f"Cancelled large download: {sanitize_for_log(safe_title)}")
                    raise yt_dlp.DownloadError("File too large (>150MB)")

        class QuietLogger:
            """Custom logger to suppress yt-dlp noise"""
            def debug(self, msg): pass
            def info(self, msg): pass
            def warning(self, msg): pass
            def error(self, msg): 
                if "ERROR:" in msg and not "Got error:" in msg:
                    logger.debug(f"yt-dlp error: {msg}")
        
        return {
            'outtmpl': str(video_dir / f'{safe_title}_%(id)s.%(ext)s'),
            'format': 'bestvideo+bestaudio/best',
            'writeinfojson': False,
            'writesubtitles': False,
            'writeautomaticsub': False,
            'ignoreerrors': False,
            'no_warnings': True,
            'quiet': True,
            'extractaudio': False,
            'embed_subs': False,
            'merge_output_format': 'mp4',
            'retries': 0,
            'max_filesize': MAX_FILE_SIZE_BYTES,
            'progress_hooks': [progress_hook],
            'logger': QuietLogger(),
            'noprogress': True,
            'no_color': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        }
    
    def _handle_download_error(self, error, safe_title):
        """Handle and categorize download errors"""
        error_msg = str(error)
        
        if "429" in error_msg or "Too Many Requests" in error_msg:
            print_warning(f"Rate limited (max retries): {safe_title[:40]}...")
        elif "not a video" in error_msg.lower() or "animated image" in error_msg.lower():
            print_warning(f"Skipped (not a video): {safe_title[:40]}...")
        elif "403" in error_msg or "forbidden" in error_msg.lower():
            print_warning(f"Skipped (access denied): {safe_title[:40]}...")
        elif "sign in" in error_msg.lower() or "age" in error_msg.lower():
            print_warning(f"Skipped (age-restricted): {safe_title[:40]}...")
        elif "format" in error_msg.lower() and "not available" in error_msg.lower():
            print_warning(f"Skipped (format unavailable): {safe_title[:40]}...")
        elif "empty" in error_msg.lower():
            print_warning(f"Skipped (empty file): {safe_title[:40]}...")
        elif any(keyword in error_msg.lower() for keyword in ["filesize", "too large", "file too large", "max_filesize"]):
            print_warning(f"Skipped (too large): {safe_title[:40]}...")
        else:
            print_warning(f"Failed to download: {safe_title[:40]}...")
    
    def download_video(self, url, video_dir, title, post_id=None):
        """Download video using yt-dlp with rate limiting and retry logic"""
        safe_title = sanitize_filename(title)
        
        # Check file size before downloading
        size_ok, size_reason = self._check_file_size_limits(url)
        if not size_ok:
            print_warning(f"Skipped ({size_reason}): {safe_title[:40]}...")
            logger.info(f"Skipped large file ({size_reason}): {sanitize_for_log(safe_title)}")
            return False
        
        # Retry logic for rate limiting
        for attempt in range(MAX_RETRIES):
            try:
                ydl_opts = self._get_ydl_options(video_dir, safe_title)
                
                # Completely suppress yt-dlp output
                devnull = open(os.devnull, 'w')
                
                try:
                    with contextlib.redirect_stdout(devnull), contextlib.redirect_stderr(devnull):
                        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                            ydl.download([url])
                    break  # Success, exit retry loop
                finally:
                    devnull.close()
                    
            except Exception as e:
                error_str = str(e)
                if ("429" in error_str or "Too Many Requests" in error_str) and attempt < MAX_RETRIES - 1:
                    delay = BASE_RETRY_DELAY * (2 ** attempt)  # Exponential backoff
                    print_warning(f"Rate limited during download, waiting {delay}s...")
                    logger.info(f"Download rate limit, waiting {delay}s for {sanitize_for_log(safe_title)}")
                    time.sleep(delay)
                    continue
                else:
                    # Handle the error and return False
                    if isinstance(e, yt_dlp.DownloadError):
                        logger.warning(f"yt-dlp download error for {url}: {e}")
                    else:
                        logger.warning(f"yt-dlp general error for {url}: {e}")
                    
                    self._handle_download_error(e, safe_title)
                    return False
        
        # Check if downloaded files are too large and remove them
        for file_path in video_dir.glob(f'{safe_title}_*'):
            if file_path.is_file():
                file_size_mb = file_path.stat().st_size / (1024 * 1024)
                if file_size_mb > MAX_FILE_SIZE_MB:
                    file_path.unlink()  # Delete the large file
                    print_warning(f"Removed large file ({file_size_mb:.1f}MB): {safe_title[:40]}...")
                    logger.info(f"Removed large downloaded file ({file_size_mb:.1f}MB): {sanitize_for_log(safe_title)}")
                    return False
        
        logger.info(f"Successfully downloaded: {sanitize_for_log(safe_title)}")
        print_success(f"Downloaded: {safe_title[:50]}...")
        if post_id:
            self.tracker.add_to_tracker(post_id)
        return True
    
    def download_reddit_video(self, post_data, subreddit_dir, title, post_id):
        """Special handler for Reddit hosted videos"""
        try:
            subreddit = post_data.get('subreddit')
            
            # Create video directory with title file
            video_dir = self.create_video_directory(subreddit_dir, title)
            
            if post_id and subreddit:
                reddit_url = f"https://www.reddit.com/r/{subreddit}/comments/{post_id}/"
                logger.info(f"Downloading Reddit video from: {reddit_url}")
                print_progress(f"Downloading: {title[:50]}...")
                success = self.download_video(reddit_url, video_dir, title, post_id)
                if success:
                    print_folder(f"Saved to: {video_dir.name}/")
                return success
            else:
                # Fallback to HLS URL if available
                media = post_data.get('media') or post_data.get('secure_media')
                if media and 'reddit_video' in media:
                    reddit_video = media['reddit_video']
                    hls_url = reddit_video.get('hls_url')
                    if hls_url:
                        logger.info(f"Using HLS URL for: {sanitize_for_log(title[:30])}")
                        print_progress(f"Downloading: {title[:50]}...")
                        success = self.download_video(hls_url, video_dir, title, post_id)
                        if success:
                            print_folder(f"Saved to: {video_dir.name}/")
                        return success
                
        except Exception as e:
            logger.error(f"Failed to download Reddit video: {e}")
            return False
        
        return False
