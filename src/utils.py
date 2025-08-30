"""
Utility functions for RddtSlayer
"""

import re
import os
import sys
import subprocess
from colorama import Fore, Style, init

# Initialize colorama for Windows compatibility
init(autoreset=True)

def install_dependencies():
    """Install required packages if they're missing"""
    required_packages = ['yt-dlp', 'requests', 'colorama']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Installing missing dependencies: {', '.join(missing_packages)}")
        for package in missing_packages:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✓ Successfully installed {package}")
            except subprocess.CalledProcessError:
                print(f"✗ Failed to install {package}")
                print(f"Please manually install: pip install {package}")
                sys.exit(1)
        print("All dependencies installed successfully!")

def sanitize_filename(filename):
    """Sanitize filename for Windows/Unix compatibility"""
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    if len(filename) > 100:
        filename = filename[:100]
    return filename

def sanitize_for_log(text):
    """Sanitize text for safe logging by removing problematic Unicode characters"""
    try:
        # Keep only ASCII and common Unicode characters, replace others with ?
        return text.encode('ascii', errors='replace').decode('ascii')
    except:
        return str(text).encode('ascii', errors='replace').decode('ascii')

# Color printing functions
def print_info(message):
    print(f"{Fore.CYAN}ℹ️  {message}{Style.RESET_ALL}")

def print_success(message):
    print(f"{Fore.GREEN}✅ {message}{Style.RESET_ALL}")

def print_warning(message):
    print(f"{Fore.YELLOW}⚠️  {message}{Style.RESET_ALL}")

def print_error(message):
    print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")

def print_progress(message):
    print(f"{Fore.MAGENTA}📥 {message}{Style.RESET_ALL}")

def print_header(message):
    print(f"{Fore.BLUE}{Style.BRIGHT}🚀 {message}{Style.RESET_ALL}")

def print_folder(message):
    print(f"{Fore.YELLOW}📁 {message}{Style.RESET_ALL}")

def print_banner():
    """Print the RddtSlayer banner"""
    print(f"{Fore.RED}{Style.BRIGHT}")
    print("██████╗ ██████╗ ██████╗ ████████╗    ███████╗██╗      █████╗ ██╗   ██╗███████╗██████╗ ")
    print("██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝    ██╔════╝██║     ██╔══██╗╚██╗ ██╔╝██╔════╝██╔══██╗")
    print("██████╔╝██║  ██║██║  ██║   ██║       ███████╗██║     ███████║ ╚████╔╝ █████╗  ██████╔╝")
    print("██╔══██╗██║  ██║██║  ██║   ██║       ╚════██║██║     ██╔══██║  ╚██╔╝  ██╔══╝  ██╔══██╗")
    print("██║  ██║██████╔╝██████╔╝   ██║       ███████║███████╗██║  ██║   ██║   ███████╗██║  ██║")
    print("╚═╝  ╚═╝╚═════╝ ╚═════╝    ╚═╝       ╚══════╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝")
    print(f"{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{Style.BRIGHT}🗡️ RddtSlayer v2.0{Style.RESET_ALL}")
    print(f"{Fore.GREEN}🚫 No Reddit API credentials needed!{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}📱 Downloads from subreddits in subreddits.txt{Style.RESET_ALL}")
    print(f"{Fore.BLUE}📊 Gets top 100 posts of the day per subreddit{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}📁 Organizes videos into folders{Style.RESET_ALL}")
    print(f"{Fore.RED}⚡ Reddit-hosted videos only!{Style.RESET_ALL}")
    print(f"{Fore.RED}=" * 75 + f"{Style.RESET_ALL}")
    print()

def print_completion():
    """Print completion message"""
    print()
    print(f"{Fore.GREEN}{Style.BRIGHT}=" * 75 + f"{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{Style.BRIGHT}✅ All downloads completed!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}📂 Check the 'downloads' folder for your videos{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}📝 Check 'cache/rddtslayer.log' for detailed logs{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{Style.BRIGHT}=" * 75 + f"{Style.RESET_ALL}")
