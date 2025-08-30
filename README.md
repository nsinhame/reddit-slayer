# RddtSlayer - Reddit Video Downloader & Digital Archive Terminator

A powerful, modular Python application that downloads top video posts from specified Reddit subreddits, with support for both file-based and interactive usage.

```
██████╗ ██████╗ ██████╗ ████████╗    ███████╗██╗      █████╗ ██╗   ██╗███████╗██████╗ 
██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝    ██╔════╝██║     ██╔══██╗╚██╗ ██╔╝██╔════╝██╔══██╗
██████╔╝██║  ██║██║  ██║   ██║       ███████╗██║     ███████║ ╚████╔╝ █████╗  ██████╔╝
██╔══██╗██║  ██║██║  ██║   ██║       ╚════██║██║     ██╔══██║  ╚██╔╝  ██╔══╝  ██╔══██╗
██║  ██║██████╔╝██████╔╝   ██║       ███████║███████╗██║  ██║   ██║   ███████╗██║  ██║
╚═╝  ╚═╝╚═════╝ ╚═════╝    ╚═╝       ╚══════╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
```

    Reddit Video Downloader & Digital Archive Terminator 🗡️
         Slaying Reddit videos since 2025

## Features

- 🎯 **No Reddit API Needed**: Uses Reddit's public JSON API without authentication
- 🔄 **Duplicate Prevention**: Tracks downloaded posts to avoid re-downloading
- 📁 **Organized Storage**: Automatically organizes videos by subreddit in separate directories
- 🏗️ **Modular Architecture**: Clean, maintainable code structure with 6 specialized modules
- 🎬 **Reddit-Hosted Only**: Downloads only v.redd.it videos for quality and reliability
- 📝 **Comprehensive Tracking**: Saves download history and session logs
- 🎨 **Interactive Fallback**: User-friendly prompts when configuration file is missing
- ⚡ **Batch Processing**: Downloads from multiple subreddits automatically
- 📊 **Detailed Logging**: Session logs with download statistics and error tracking
- 🧹 **Smart Rate Limiting**: Built-in delays to respect Reddit's servers

## Quick Start

### Prerequisites

- Python 3.7+
- `yt-dlp`: Auto-installed if missing
- `requests`: Auto-installed if missing
- `colorama`: Auto-installed if missing

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/nsinhame/reddit-slayer.git
cd reddit-slayer
```

2. **Setup configuration:**
```bash
cp subreddits.example.txt subreddits.txt
```

3. **Edit your subreddit list:**
Edit `subreddits.txt` and add your desired subreddits (one per line)

## Usage

### File-Based Mode (Recommended)

Run with your configured subreddit list:

```bash
python slayer.py
```

### Interactive Mode

If `subreddits.txt` is missing, the script will prompt you:

```bash
python slayer.py
# Script will ask: "Enter subreddit name (without r/):"
```

## Directory Structure

After installation, the project has the following structure:

```
rddtslayer/
├── slayer.py               # Main entry point (~90 lines)
├── src/                    # Modular source code
│   ├── __init__.py         # Package initialization
│   ├── config.py           # Configuration and constants
│   ├── utils.py            # UI utilities and dependency management
│   ├── reddit_api.py       # Reddit JSON API interface
│   ├── tracker.py          # Download tracking system
│   ├── downloader.py       # Video download logic
│   └── reddit_downloader.py # Main orchestration class
├── subreddits.txt          # Your subreddit list (create from example)
├── subreddits.example.txt  # Template configuration file
├── cache/
│   ├── downloadTracker.txt # Tracks downloaded post IDs
│   └── rddtslayer.log      # Detailed session logs
└── downloads/
    ├── AnimalsBeingDerps/  # Videos organized by subreddit
    │   ├── video1_abc123/
    │   │   ├── video.mp4
    │   │   └── metadata.txt
    │   └── video2_def456/
    └── aww/
        └── ...
```

### Example Metadata File Content:

```
Title: Funny cat does backflip
Author: u/catowner123
Subreddit: r/AnimalsBeingDerps
Post ID: abc123xyz
URL: https://reddit.com/r/AnimalsBeingDerps/comments/abc123xyz/
Downloaded: 2025-08-31 14:30:45
```

## Configuration

### Subreddit Configuration

Create and edit `subreddits.txt`:

```bash
# Popular video subreddits
AnimalsBeingDerps
aww
funny
nextfuckinglevel
PublicFreakout
instant_regret
AbruptChaos
```

### Download Settings

The script downloads:
- **Top 100 posts** per subreddit from the past day
- **Reddit-hosted videos only** (v.redd.it)
- **With 10-second delays** between downloads
- **With 10-second delays** between subreddits

## Examples

### Download from Multiple Subreddits

```bash
# Using your configured subreddits.txt
python slayer.py
```

### Interactive Single Subreddit

```bash
# When subreddits.txt is missing
python slayer.py
# Enter: funny
```

### Automation Script

```bash
#!/bin/bash
# Daily Reddit video collection
cd /path/to/rddtslayer
python slayer.py > logs/daily_$(date +%Y%m%d).log 2>&1
```

## Technical Details

### Modular Architecture

RddtSlayer uses a clean 6-module architecture:

- **slayer.py**: Main entry point and orchestration
- **src/config.py**: Configuration constants and directory setup
- **src/utils.py**: UI utilities, banner, and dependency management
- **src/reddit_api.py**: Reddit JSON API interface and video detection
- **src/tracker.py**: Download tracking and duplicate prevention
- **src/downloader.py**: Core video downloading and file management
- **src/reddit_downloader.py**: Main downloader orchestration class

### Dependencies Check

The script automatically installs missing dependencies:

- ✅ **yt-dlp**: Required for video downloading (auto-installed)
- ✅ **requests**: Required for HTTP requests (auto-installed)
- ✅ **colorama**: Required for colored terminal output (auto-installed)

### Rate Limiting

- **10-second delay** between individual video downloads
- **10-second delay** between different subreddits
- **Respectful** to Reddit's servers and JSON API

### Error Handling

- Comprehensive logging to `cache/rddtslayer.log`
- Graceful handling of network issues and invalid posts
- Automatic retry logic for temporary failures
- Clear error messages for common issues

### File Organization

- **Videos**: Organized in `downloads/{subreddit}/{title}_{post_id}/video.ext`
- **Metadata**: Stored alongside videos as `metadata.txt`
- **Tracking**: Post IDs saved in `cache/downloadTracker.txt`

## Troubleshooting

### Common Issues

**"Could not import module"**
```bash
# Make sure src/ directory exists with all modules
ls src/
```

**"No videos found"**
- Try different subreddits (some may not have recent video posts)
- Check your internet connection
- Some subreddits may be private or restricted

**Downloads failing**
- Check the log file: `cache/rddtslayer.log`
- Ensure you have write permissions in the download directory
- Verify the subreddit names are correct (no r/ prefix needed)

### Debug Mode

Check the detailed log file for troubleshooting:

```bash
tail -f cache/rddtslayer.log
```

### Logging

The script maintains detailed logs in `cache/rddtslayer.log`:

- Session start/end times with statistics
- Subreddit processing progress and results
- Download success/failure with post details
- Error messages and network issues
- File operations and directory creation

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## License

This project is free to use by anyone. You can use, modify, and distribute this software without any restrictions.

## Disclaimer

This tool is for educational and personal use only. Please respect Reddit's Terms of Service and copyright laws. Only download content you have permission to download.

## Acknowledgments

- **The Reddit community** - For creating amazing content

**Made with ❤️ for me**