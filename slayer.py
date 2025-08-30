#!/usr/bin/env python3
"""
RddtSlayer v2.0 - Main Entry Point

Modular Reddit video downloader entry point.
See README.md for complete documentation and usage instructions.
"""

import sys
import os

# Add src directory to Python path so we can import our modules
src_path = os.path.join(os.path.dirname(__file__), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

def main():
    """Main function"""
    # Install dependencies first
    try:
        import utils  # type: ignore
        install_dependencies = utils.install_dependencies
        print_banner = utils.print_banner
        print_completion = utils.print_completion
    except ImportError as e:
        print(f"Error: Could not import utils module: {e}")
        print("Make sure src/ directory exists with utils.py")
        sys.exit(1)
    
    install_dependencies()
    
    # Now import and run the main downloader
    try:
        import reddit_downloader  # type: ignore
        RedditVideoDownloader = reddit_downloader.RedditVideoDownloader
    except ImportError as e:
        print(f"Error: Could not import reddit_downloader module: {e}")
        print("Make sure src/ directory exists with reddit_downloader.py")
        sys.exit(1)
    
    # Print banner
    print_banner()
    
    # Check if subreddits.txt exists, if not ask for interactive input
    subs_file = "subreddits.txt"
    interactive_subreddit = None
    
    if not os.path.exists(subs_file):
        print("❌ subreddits.txt file not found!")
        print("📝 You didn't provide the subreddits.txt file.")
        print("🎯 Please tell me at least one subreddit to download from.")
        print()
        
        while True:
            subreddit = input("Enter subreddit name (without r/): ").strip()
            if subreddit:
                # Remove r/ prefix if user included it
                if subreddit.lower().startswith('r/'):
                    subreddit = subreddit[2:]
                interactive_subreddit = subreddit
                break
            else:
                print("❌ Please enter a valid subreddit name!")
    
    # Initialize and run downloader
    downloader = RedditVideoDownloader()
    
    if interactive_subreddit:
        # Run with single interactive subreddit
        downloader.run_single_subreddit(
            subreddit=interactive_subreddit,
            limit=100,
            time_filter='day'
        )
    else:
        # Run with subreddits.txt file
        downloader.run(
            subs_file=subs_file,
            limit_per_sub=100,
            time_filter='day'
        )
    
    # Print completion message
    print_completion()

if __name__ == "__main__":
    main()
