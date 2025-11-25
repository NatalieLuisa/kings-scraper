"""
Main Kings County JDLS scraper using Playwright
WITH AUTOMATED CAPTCHA SOLVING using 2Captcha
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import time
import re
from database import Database
import config
from twocaptcha import TwoCaptcha
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class KingsCountyScraper:
    def __init__(self):
        self.db = Database(config.DATABASE_NAME)
        self.playwright = None
        self.browser = None
        self.page = None
        self.records_scraped = 0
        
        # Initialize 2Captcha solver
        api_key = os.getenv('CAPTCHA_API_KEY', '')
        if api_key:
            self.captcha_solver = TwoCaptcha(api_key)
        else:
            self.captcha_solver = None

    # =========================
    # BROWSER / NAVIGATION
    # =========================

    def start_browser(self):
        print("🌐 Starting browser...")
        self.playwright = sync_playwright().start()
        
        # Launch with more "human-like" settings
        self.browser = self.playwright.chromium.launch(
            headless=config.HEADLESS,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process'
            ]
        )
        
        self.page = self.browser.new_page()
        
        # Set realistic user agent
        self.page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        # Hide automation markers
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        self.page.set_default_timeout(120000)
        print("✅ Browser started")

    def navigate_to_search(self):
        print("📍 Navigating to Kings County website...")

        self.page.goto(config.BASE_URL, wait_until="networkidle", timeout=120000)
        time.sleep(3)

        print("🔍 Clicking 'Search As Guest'...")
        self.page.wait_for_selector('a:has-text("Search As Guest")', timeout=120000)
        self.page.click('a:has-text("Search As Guest")')
        time.sleep(3)

        print("📂 Navigating to County Filing & JDLS Search...")
        self.page.wait_for_selector('a:has-text("County Filing & JDLS Search")', timeout=120000)
        self.page.click('a:has-text("County Filing & JDLS Search")')
        time.sleep(3)

        print("✅ Reached search page")

    def fill_search_form(self):
        print(f"📝 Filling search form: {config.START_DATE} to {config.END_DATE}")

        self.page.select_option('select[name="book"]', value='0')
        time.sleep(1)

        from_date_input = self.page.locator('input[name="fromFileDate"]')
        from_date_input.fill(config.START_DATE)
        time.sleep(1)

        to_date_input = self.page.locator('input[name="toFileDate"]')
        to_date_input.fill(config.END_DATE)
        time.sleep(1)

        print("✅ Form filled")

    def wait_for_captcha_auto(self):
        """
        Automatically solve reCAPTCHA v2 using 2Captcha service
        """
        print("\n" + "🤖" * 30)
        print("\n⚠️  CAPTCHA DETECTED - AUTO-SOLVING ⚠️")
        print("=" * 60)
        
        if not self.captcha_solver:
            print("❌ ERROR: CAPTCHA_API_KEY not set!")
            print("   Set environment variable CAPTCHA_API_KEY with your 2Captcha API key")
            raise Exception("Missing CAPTCHA_API_KEY")
        
        try:
            print("🔄 Sending CAPTCHA to 2Captcha service...")
            print("   Site Key: 6LfmfjYUAAAAAMujuZ5wPlqjGqVYr7Ie4okh5aF-")
            print("   This typically takes 15-30 seconds...")
            
            # Solve the reCAPTCHA
            result = self.captcha_solver.recaptcha(
                sitekey='6LfmfjYUAAAAAMujuZ5wPlqjGqVYr7Ie4okh5aF-',
                url='https://iapps.courts.state.ny.us/webccos/kingscc/'
            )
            
            captcha_response = result['code']
            print("✅ CAPTCHA solved successfully!")
            print(f"   Response token: {captcha_response[:50]}...")
            
            # Inject the solution into the page
            print("🔧 Injecting CAPTCHA solution into page...")
            
            self.page.evaluate(f"""
                var textarea = document.getElementById('g-recaptcha-response');
                if (textarea) {{
                    textarea.innerHTML = '{captcha_response}';
                    textarea.value = '{captcha_response}';
                }}
            """)
            
            # Also try to set it in any other textarea with the g-recaptcha-response name
            try:
                self.page.evaluate(f"""
                    var textareas = document.getElementsByName('g-recaptcha-response');
                    for (var i = 0; i < textareas.length; i++) {{
                        textareas[i].value = '{captcha_response}';
                        textareas[i].innerHTML = '{captcha_response}';
                    }}
                """)
            except:
                pass
            
            # Trigger the reCAPTCHA callback if it exists
            try:
                self.page.evaluate("""
                    if (typeof ___grecaptcha_cfg !== 'undefined') {
                        var clients = ___grecaptcha_cfg.clients;
                        for (var id in clients) {
                            if (clients[id] && clients[id].callback) {
                                clients[id].callback();
                            }
                        }
                    }
                """)
            except:
                pass
            
            print("✅ CAPTCHA solution injected!")
            print("=" * 60 + "\n")
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ CAPTCHA solving failed: {e}")
            print("   Please check:")
            print("   1. Your 2Captcha API key is correct")
            print("   2. Your 2Captcha account has sufficient balance")
            print("   3. You're connected to the internet")
            raise

    def submit_search(self):
        print("🔎 Submitting search...")
        self.page.click('input[value="Search"]')
        time.sleep(5)
        print("✅ Search submitted, loading results...")

    # =========================
    # HELPERS
    # =========================

    def parse_address(self, address_str):
        """
        Parse address string to extract city + zip.
        ONLY populate state if it's a valid US state code!
        """
        result = {'city': '', 'state': '', 'zip': ''}

        if not address_str:
            return result

        # ZIP
        zip_match = re.search(r'\b(\d{5})(?:-\d{4})?\b', address_str)
        if zip_match:
            result['zip'] = zip_match.group(1)

        # City
        if 'BROOKLYN' in address_str.upper():
            result['city'] = 'Brooklyn'

        # State - ONLY valid US state codes (not street abbreviations like ST, DR, etc.)
        valid_states = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
            'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
            'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
            'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
            'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
            'DC', 'PR', 'VI', 'GU', 'AS', 'MP'
        }
        
        # Find all 2-letter uppercase words
        two_letter_words = re.findall(r'\b([A-Z]{2})\b', address_str)
        for word in two_letter_words:
            if word in valid_states:
                result['state'] = word
                break  # Take first valid state found

        return result

    def format_date(self, date_str):
        if not date_str:
            return ''

        try:
            date_part = date_str.split()[0] if ' ' in date_str else date_str
            month, day, year = date_part.split('/')
            return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        except Exception as e:
            if config.VERBOSE:
                print(f"⚠️  Error formatting date '{date_str}': {e}")
            return date_str

    def parse_name(self, name_str):
        result = {'first_name': '', 'last_name': '', 'full_name': name_str or ''}

        if not name_str:
            return result

        if ',' in name_str:
            last, first = name_str.split(',', 1)
            result['last_name'] = last.strip()
            result['first_name'] = first.strip()
            result['full_name'] = f"{result['first_name']} {result['last_name']}".strip()
        else:
            result['full_name'] = name_str.strip()

        return result

    # =========================
    # DETAIL PAGE SCRAPING - FIXED FOR CONTROL NUMBER VARIANTS
    # =========================

    def scrape_detail_page(self, control_number):
        try:
            detail_data = {
                'control_number': control_number,
                'docketing_date': '',
                'effective_date': '',
                'type': '',
                'county': 'Kings',
                'court': '',
                'index_number': '',
                'amount': '',
                'debtor_name': '',
                'debtor_first_name': '',
                'debtor_last_name': '',
                'debtor_street_address': '',
                'debtor_address_1': '',
                'debtor_address_2': '',
                'debtor_city': '',
                'debtor_state': '',
                'debtor_zip_code': '',
                'creditor_name': '',
                'creditor_first_name': '',
                'creditor_last_name': '',
                'creditor_street_address': '',
                'creditor_address_1': '',
                'creditor_address_2': '',
                'creditor_city': '',
                'creditor_state': '',
                'creditor_zip_code': '',
                'creditor_attorney_name': '',
                'creditor_attorney_street_address': '',
                'creditor_attorney_city': '',
                'creditor_attorney_zip_code': '',
                'satisfaction_info_type': '',
                'satisfaction_info_date': '',
                'satisfaction_info_sheriff_execution': '',
                'satisfaction_info_oper_id': '',
                'remarks': ''
            }

            # Top section
            try:
                type_elem = self.page.locator('div:has(> label:has-text("Type:")) span').first
                detail_data['type'] = type_elem.inner_text().strip()
            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error extracting type: {e}")

            try:
                county_elem = self.page.locator('div:has(> label:has-text("County:")) span').first
                detail_data['county'] = county_elem.inner_text().strip()
            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error extracting county: {e}")

            try:
                court_elem = self.page.locator('div:has(> label:has-text("Court:")) span').first
                detail_data['court'] = court_elem.inner_text().strip()
            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error extracting court: {e}")
                        # Skip CRIMINAL COURT cases – don't save anything for them
            if "CRIMINAL COURT" in detail_data['court'].upper():
                if config.VERBOSE:
                    print(f"⚠️  Skipping CRIMINAL COURT case for control_number {control_number}")
                return None


            try:
                index_elem = self.page.locator('div:has(> label:has-text("Index #:")) span').first
                detail_data['index_number'] = index_elem.inner_text().strip()
            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error extracting index number: {e}")

            # FIXED: Control Numbers table - Find the SPECIFIC control number row
            debtor_name_from_control_table = None
            try:
                control_table = self.page.locator('table:has-text("Control Numbers")').first
                all_rows = control_table.locator('tbody tr').all()

                # Find the row that matches THIS control number
                for row in all_rows:
                    cells = row.locator('td').all()
                    if len(cells) > 0:
                        row_control_num = cells[0].inner_text().strip()
                        
                        if row_control_num == control_number:
                            # Found the matching row! Extract data from THIS row
                            
                            # Get column indices from headers
                            headers = control_table.locator('thead th').all()
                            debtor_idx = -1
                            docketing_idx = -1
                            effective_idx = -1
                            amount_idx = -1

                            for i, header in enumerate(headers):
                                ht = header.inner_text().strip()
                                if 'Debtor' in ht:
                                    debtor_idx = i
                                elif 'Docketing Date' in ht:
                                    docketing_idx = i
                                elif 'Effective Date' in ht:
                                    effective_idx = i
                                elif 'Amount' in ht:
                                    amount_idx = i

                            # Extract debtor name from this specific row
                            if debtor_idx >= 0 and len(cells) > debtor_idx:
                                debtor_name_from_control_table = cells[debtor_idx].inner_text().strip()
                            
                            # Extract dates and amount
                            if docketing_idx >= 0 and len(cells) > docketing_idx:
                                raw = cells[docketing_idx].inner_text().strip()
                                detail_data['docketing_date'] = self.format_date(raw)

                            if effective_idx >= 0 and len(cells) > effective_idx:
                                raw = cells[effective_idx].inner_text().strip()
                                detail_data['effective_date'] = self.format_date(raw)

                            if amount_idx >= 0 and len(cells) > amount_idx:
                                detail_data['amount'] = cells[amount_idx].inner_text().strip()
                            
                            break  # Found our row, stop looking

                if config.VERBOSE:
                    print(
                        f"      📊 Debtor={debtor_name_from_control_table}, "
                        f"Docketing={detail_data['docketing_date']}, "
                        f"Effective={detail_data['effective_date']}, "
                        f"Amount={detail_data['amount']}"
                    )

            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error parsing Control Numbers table: {e}")

            # FIXED: Parties table - Find the debtor that matches the name from Control Numbers table
            try:
                party_rows = self.page.locator('table:has-text("Parties") tbody tr').all()

                # Normalize the debtor name for matching (remove extra commas/spaces)
                def normalize_name(name):
                    if not name:
                        return ""
                    # Remove multiple commas, extra spaces, and standardize
                    normalized = re.sub(r',+', ',', name)  # Multiple commas to single
                    normalized = re.sub(r'\s+', ' ', normalized)  # Multiple spaces to single
                    normalized = normalized.strip().upper()
                    return normalized

                normalized_debtor_name = normalize_name(debtor_name_from_control_table)

                for row in party_rows:
                    cells = row.locator('td').all()
                    if len(cells) < 3:
                        continue

                    name = cells[0].inner_text().strip()
                    party_type = cells[1].inner_text().strip()
                    address = cells[2].inner_text().strip()

                    # FIXED: Flexible name matching - handles comma differences
                    # "NGUYEN, THIEN KIM, HUYNH" matches "NGUYEN, THIEN KIM HUYNH"
                    if 'Debtor' in party_type:
                        normalized_party_name = normalize_name(name)
                        
                        # Try exact match first
                        if normalized_party_name == normalized_debtor_name:
                            name_parts = self.parse_name(name)
                            detail_data['debtor_name'] = name_parts['full_name']
                            detail_data['debtor_first_name'] = name_parts['first_name']
                            detail_data['debtor_last_name'] = name_parts['last_name']

                            detail_data['debtor_street_address'] = address
                            detail_data['debtor_address_1'] = address

                            addr_parts = self.parse_address(address)
                            detail_data['debtor_city'] = addr_parts['city']
                            detail_data['debtor_state'] = addr_parts['state']
                            detail_data['debtor_zip_code'] = addr_parts['zip']
                        # Try fuzzy match - remove ALL commas and compare
                        elif normalized_party_name.replace(',', '') == normalized_debtor_name.replace(',', ''):
                            name_parts = self.parse_name(name)
                            detail_data['debtor_name'] = name_parts['full_name']
                            detail_data['debtor_first_name'] = name_parts['first_name']
                            detail_data['debtor_last_name'] = name_parts['last_name']

                            detail_data['debtor_street_address'] = address
                            detail_data['debtor_address_1'] = address

                            """addr_parts = self.parse_address(address)
                            detail_data['debtor_city'] = addr_parts['city']
                            detail_data['debtor_state'] = addr_parts['state']
                            detail_data['debtor_zip_code'] = addr_parts['zip']"""

                    elif 'Creditor Attorney' in party_type:
                        detail_data['creditor_attorney_name'] = name
                        detail_data['creditor_attorney_street_address'] = address

                        addr_parts = self.parse_address(address)
                        detail_data['creditor_attorney_city'] = addr_parts['city']
                        detail_data['creditor_attorney_zip_code'] = addr_parts['zip']

                    elif 'Creditor' in party_type:
                        name_parts = self.parse_name(name)
                        detail_data['creditor_name'] = name_parts['full_name']
                        detail_data['creditor_first_name'] = name_parts['first_name']
                        detail_data['creditor_last_name'] = name_parts['last_name']

                        detail_data['creditor_street_address'] = address
                        detail_data['creditor_address_1'] = address

                        # City, state, zip will be filled by separate scraper
                        # addr_parts = self.parse_address(address)
                        # detail_data['creditor_city'] = addr_parts['city']
                        # detail_data['creditor_state'] = addr_parts['state']
                        # detail_data['creditor_zip_code'] = addr_parts['zip']

            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error parsing Parties table: {e}")

            # Remarks table
            try:
                remarks_rows = self.page.locator('table:has-text("Remarks") tbody tr').all()
                remarks_list = []
                for row in remarks_rows:
                    cells = row.locator('td').all()
                    if len(cells) >= 3:
                        remark = cells[2].inner_text().strip()
                        if remark:
                            remarks_list.append(remark)
                if remarks_list:
                    detail_data['remarks'] = '; '.join(remarks_list)
            except Exception as e:
                if config.VERBOSE:
                    print(f"⚠️  Error parsing Remarks: {e}")

            return detail_data

        except Exception as e:
            print(f"❌ Error scraping detail page for {control_number}: {e}")
            return None

    # =========================
    # RESULTS PAGE - FIXED FOR PAGINATION
    # =========================

    def go_back_to_results(self):
        """Navigate back to results page with multiple fallback methods"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Method 1: Click the Back button
                self.page.click('text=Back', timeout=10000)
                time.sleep(config.DELAY_BETWEEN_PAGES)
                return
            except Exception as e1:
                if config.VERBOSE and attempt == 0:
                    print(f"      ⚠️ Back button failed: {e1}")
                
                try:
                    # Method 2: Use browser back
                    self.page.go_back(timeout=10000, wait_until="domcontentloaded")
                    time.sleep(config.DELAY_BETWEEN_PAGES)
                    return
                except Exception as e2:
                    if attempt < max_retries - 1:
                        if config.VERBOSE:
                            print(f"      ⚠️ Retry {attempt + 1}/{max_retries}: Navigation failed, trying again...")
                        time.sleep(2)
                    else:
                        print(f"      ❌ Failed to go back after {max_retries} attempts")
                        raise

    def scrape_page_with_details(self):
        print("\n" + "=" * 60)
        print("📋 PHASE 1: Scraping results list...")
        print("=" * 60)

        # FIXED: Exclude pagination table by specifying NOT .navList
        rows_locator = self.page.locator('table:not(.navList) tbody tr')
        row_count = rows_locator.count()
        print(f"📄 Found {row_count} data rows (excluding pagination)")

        if row_count == 0:
            print("⚠️ No rows found in results table")
            return

        print("\n" + "=" * 60)
        print(f"📋 PHASE 2: Clicking into detail pages...")
        print("=" * 60 + "\n")

        for i in range(row_count):
            rows_locator = self.page.locator('table:not(.navList) tbody tr')
            if rows_locator.count() <= i:
                print(f"   ⚠️ Row index {i} no longer exists, skipping")
                continue

            row = rows_locator.nth(i)
            
            link = row.locator('a').first
            if link.count() == 0:
                if config.VERBOSE:
                    print(f"🔍 [{i+1}/{row_count}] No clickable link in row, skipping")
                continue

            control_number = link.inner_text().strip()
            
            # Validate control number format
            if not re.match(r'^\d{7}-\d+$', control_number):
                if config.VERBOSE:
                    print(f"   ⏭️ Skipping invalid control number: '{control_number}'")
                continue

            print(f"🔍 [{i+1}/{row_count}] Processing: {control_number}")

            try:
                link.click()
                time.sleep(config.DELAY_BETWEEN_DETAILS)

                detailed_record = self.scrape_detail_page(control_number)
                if detailed_record:
                    if self.db.insert_judgment(detailed_record):
                        self.records_scraped += 1
                        print("   ✅ Saved to database")
                    else:
                        print("   ⚠️ Insert failed (duplicate or DB error)")
                else:
                    print("   ⚠️ Failed to extract detail data | skipping(criminal court?)")

            except Exception as e:
                print(f"   ❌ Error clicking/scraping {control_number}: {e}")

            self.go_back_to_results()
            time.sleep(config.DELAY_BETWEEN_DETAILS)

    def go_to_next_page(self):
        """Navigate to next page using pagination links"""
        try:
            page_links = self.page.locator('table.navList td a').all()

            if len(page_links) == 0:
                print("⚠️  No pagination links found")
                return False

            current_page = 1
            for link in page_links:
                href = link.get_attribute('href')
                span_text = link.locator('span').inner_text().strip()
                if not href and span_text.isdigit():
                    current_page = int(span_text)
                    break

            print(f"📍 Currently on page {current_page}")

            next_page_num = current_page + 1
            next_link = None

            for link in page_links:
                href = link.get_attribute('href')
                span_text = link.locator('span').inner_text().strip()
                
                if href and span_text.isdigit() and int(span_text) == next_page_num:
                    next_link = link
                    break

            if not next_link:
                for link in page_links:
                    href = link.get_attribute('href')
                    span_text = link.locator('span').inner_text().strip()
                    
                    if href and span_text.isdigit() and int(span_text) > current_page:
                        next_link = link
                        next_page_num = int(span_text)
                        break

            if next_link:
                print(f"➡️  Going to page {next_page_num}")
                next_link.click()
                time.sleep(config.DELAY_BETWEEN_PAGES)
                return True
            else:
                print("⚠️  No next page found - reached the end")
                return False

        except Exception as e:
            print(f"❌ Error navigating to next page: {e}")
            import traceback
            traceback.print_exc()
            return False

    def scrape_all_pages(self):
        """Main loop - scrapes all pages"""
        page_num = 1
        while True:
            print(f"\n{'=' * 60}")
            print(f"📄 PAGE {page_num}")
            print(f"{'=' * 60}")

            self.scrape_page_with_details()

            if not self.go_to_next_page():
                print("\n🏁 No more pages - scraping complete!")
                break

            page_num += 1
            print(f"\n📊 Progress: {self.records_scraped} records saved so far")

            if page_num > config.MAX_PAGES_PER_RUN:
                print(f"⚠️  Reached safety limit of {config.MAX_PAGES_PER_RUN} pages. Stopping.")
                break

    # =========================
    # MAIN
    # =========================

    def run(self):
        try:
            print("\n" + "=" * 60)
            print("🚀 STARTING KINGS COUNTY SCRAPER")
            print("=" * 60)
            print(f"📅 Date Range: {config.START_DATE} to {config.END_DATE}")
            print(f"💾 Database: {config.DATABASE_NAME}")
            print("=" * 60 + "\n")

            self.start_browser()
            self.navigate_to_search()
            self.fill_search_form()
            self.wait_for_captcha_auto()
            self.submit_search()
            self.scrape_all_pages()

            print("\n" + "=" * 60)
            print("✅ SCRAPING COMPLETE!")
            print("=" * 60)
            print(f"📊 Total records scraped: {self.records_scraped}")
            print(f"💾 Database: {config.DATABASE_NAME}")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            self.db.close()


if __name__ == "__main__":
    scraper = KingsCountyScraper()
    scraper.run()