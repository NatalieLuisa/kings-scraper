"""
Configuration settings for Kings County JDLS Scraper
OPTIMIZED FOR DOCKER PARALLEL PROCESSING
"""
import os

# ===== DATE RANGE (read from environment or use defaults) =====
START_DATE = os.getenv('START_DATE', "01/01/2023")
END_DATE = os.getenv('END_DATE', "01/08/2023")

# ===== DATABASE SETTINGS =====
# Each container gets its own database
DATABASE_NAME = os.getenv('DATABASE_NAME', "kings_county_judgments.db")

# ===== BROWSER SETTINGS =====
HEADLESS = False  # Must be True for Docker
BROWSER_TIMEOUT = 60000  # Milliseconds (60 seconds)

# ===== TIMING SETTINGS =====
DELAY_BETWEEN_PAGES = 0.5  # Seconds to wait between page loads
DELAY_BETWEEN_DETAILS = 0.5  # Seconds to wait when clicking into details
CAPTCHA_WAIT_TIME = 300  # Max seconds to wait for manual CAPTCHA solving (5 minutes)

# Politeness delays (to avoid being blocked)
MIN_DELAY = 1  # Minimum delay in seconds
MAX_DELAY = 3  # Maximum delay in seconds

# ===== WEBSITE URLs =====
BASE_URL = "https://iapps.courts.state.ny.us/webccos/kingscc/"
SEARCH_URL = "https://iapps.courts.state.ny.us/webccos/kingscc/indexSearch"

# ===== EXPORT SETTINGS =====
EXPORT_FOLDER = "exports"
EXCEL_FILENAME = f"Kings_County_Data_{START_DATE.replace('/', '-')}_to_{END_DATE.replace('/', '-')}.xlsx"

# ===== ERROR HANDLING =====
MAX_RETRIES = 3  # Number of times to retry failed page loads
CONTINUE_ON_ERROR = True  # Continue scraping even if some records fail

# ===== LOGGING =====
LOG_FILE = f"scraper_{START_DATE.replace('/', '-')}.log"
VERBOSE = True  # Print detailed progress messages
LOG_TO_FILE = True  # Also write logs to file

# ===== MEMORY OPTIMIZATION =====
BATCH_SIZE = 50  # Commit to database every N records
CHECKPOINT_FREQUENCY = 100  # Save progress checkpoint every N records

# ===== SAFETY LIMITS =====
MAX_PAGES_PER_RUN = 1000  # Maximum pages to scrape in one run
MAX_RECORDS_PER_RUN = 10000  # Maximum records to scrape in one run

# ===== DATA QUALITY =====
SKIP_DUPLICATES = True  # Skip records that already exist in database
VALIDATE_DATA = True  # Perform basic validation on extracted data