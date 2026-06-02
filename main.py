import time
from bs4 import BeautifulSoup
import psutil
import os
from colorama import Fore, Style
import requests
import json
import time
import datetime
import random
from enum import Enum
import asyncio
import string
import zendriver as uc
import multiprocessing
import sys
from pystyle import Center
from datetime import datetime, timedelta, timezone
import shutil
import tempfile
import imaplib
import email
import re
from notifypy import Notify
from mails import create_mail, generate_mails

with open('config.json', 'r') as f:
    config = json.load(f)

RESET = "\033[0m"
ANSI_PATTERN = re.compile(r'\033\[[0-9;]*m')
def write_print(text, interval=0.01, hide_cursor=True, end=RESET):
    if hide_cursor:
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()
    i = 0
    while i < len(text):
        if text[i] == '\033':  
            match = ANSI_PATTERN.match(text, i)
            if match:
                sys.stdout.write(match.group())  
                sys.stdout.flush()
                i = match.end()
                continue
        sys.stdout.write(text[i])
        sys.stdout.flush()
        time.sleep(interval)
        i += 1
    sys.stdout.write(end)
    sys.stdout.flush()
    if hide_cursor:
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()
class LogLevel(Enum):
    DEBUG = 1
    INFO = 2
    WARNING = 3
    SUCCESS = 4
    ERROR = 5
    CRITICAL = 6
class Logger:
    def __init__(self, level: LogLevel = LogLevel.DEBUG):
        self.level = level
        self.prefix = "\033[38;5;176m[\033[38;5;97melitetokens\033[38;5;176m] "
        self.WHITE = "\u001b[37m"
        self.MAGENTA = "\033[38;5;97m"
        self.BRIGHT_MAGENTA = "\033[38;2;157;38;255m"
        self.LIGHT_CORAL = "\033[38;5;210m"
        self.RED = "\033[38;5;196m"
        self.GREEN = "\033[38;5;40m"
        self.YELLOW = "\033[38;5;220m"
        self.BLUE = "\033[38;5;21m"
        self.PINK = "\033[38;5;176m"
        self.CYAN = "\033[96m"
    def get_time(self):
        return datetime.now().strftime("%H:%M:%S")
    def _should_log(self, message_level: LogLevel) -> bool:
        return message_level.value >= self.level.value
    def _write(self, level_color, level_tag, message):
        write_print(f"{self.prefix}[{self.BRIGHT_MAGENTA}{self.get_time()}{self.PINK}] {self.PINK}[{level_color}{level_tag}{self.PINK}] -> {level_color}{message}{Style.RESET_ALL}", interval=0.01)
        print()
    def info(self, message: str):
        if self._should_log(LogLevel.INFO):
            self._write(self.CYAN, "!", message)
    def success(self, message: str):
        if self._should_log(LogLevel.SUCCESS):
            self._write(self.GREEN, "Success", message)
    def warning(self, message: str):
        if self._should_log(LogLevel.WARNING):
            self._write(self.YELLOW, "Warning", message)
    def error(self, message: str):
        if self._should_log(LogLevel.ERROR):
            self._write(self.RED, "Error", message)
    def debug(self, message: str):
        if self._should_log(LogLevel.DEBUG):
            self._write(self.BLUE, "DEBUG", message)
    def failure(self, message: str):
        if self._should_log(LogLevel.ERROR):
            self._write(self.RED, "Failure", message)
log = Logger()

def generate_random_name():
    return ''.join(random.choices(string.ascii_letters, k=8))

def generate_random_password(length=16):
    """Generate a random password with letters, numbers, and special characters."""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(random.choices(characters, k=length))

paassword = "$TermTUSiCE2169#"
def account_ratelimit(email=None, nam=None):
    try:
        headers = {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-US,en;q=0.5",
            "Content-Type": "application/json",
            "DNT": "1",
            "Host": "discord.com",
            "Origin": "https://discord.com",
            "Referer": "https://discord.com/register",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "Sec-GPC": "1",
            "TE": "trailers",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
            "X-Debug-Options": "bugReporterEnabled",
            "X-Discord-Locale": "en-US",
            "X-Discord-Timezone": "Asia/Calcutta",
        }
        mailbaba = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=10))
        email = mailbaba + "@gmail.com"
        nam = generate_random_name()
        data = {
            'email': email,
            'password': paassword,
            'date_of_birth': "2000-09-20",
            'username': email,
            'global_name': nam,
            'consent': True,
            'captcha_service': 'hcaptcha',
            'captcha_key': None,
            'invite': None,
            'promotional_email_opt_in': False,
            'gift_code_sku_id': None
        }
        req = requests.post('https://discord.com/api/v9/auth/register', json=data, headers=headers)
        try:
            resp_data = req.json()
        except Exception as je:
            return 1
        if req.status_code == 429 or 'retry_after' in resp_data:
            limit = resp_data.get('retry_after', 1)
            return int(float(limit)) + 1 if limit else 1
        else:
            return 1
    except Exception as e:
        log.failure(f"❌ Account ratelimit crashed: {e}")
        return 1
    
def countdown_timer(duration):
    for i in range(duration):
        sys.stdout.write(
            f"\r\033[38;5;176m[\033[38;5;97melitetokens\033[38;5;176m] "
            f"[{datetime.now().strftime('%H:%M:%S')}]\033[38;5;176m "
            f"[{Fore.CYAN}!{Style.RESET_ALL}\033[38;5;176m] -> "
            f"{Fore.YELLOW}[{i+1:02d}/{duration}] Waiting before generating next token...{Style.RESET_ALL}"
        )
        sys.stdout.flush()
        time.sleep(1)
    print() 

def close_chrome(profile_dir):
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if 'chrome' in proc.info['name'].lower():
                cmd = ' '.join(proc.info['cmdline']).lower()
                if profile_dir.lower() in cmd:
                    proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    shutil.rmtree(profile_dir, ignore_errors=True)

months = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

async def click_dropdown_option(tab, expected_text):
    js = f"""
        (() => {{
            const options = document.querySelectorAll('div[class*="option"]');
            for (const opt of options) {{
                if (opt && opt.innerText && opt.innerText.trim().toLowerCase() === "{expected_text.lower()}") {{
                    opt.click();
                    return true;
                }}
            }}
            return false;
        }})()
    """
    return await tab.evaluate(js)

def fetch_account_from_file():
    """Fetch an account from accounts.txt file. Auto-creates mail accounts if file is empty or doesn't exist."""
    accounts_file = "accounts.txt"
    used_file = "accounts_used.txt"
    
    # Create accounts.txt if it doesn't exist
    if not os.path.exists(accounts_file):
        log.info(f"📝 {accounts_file} not found. Creating new file...")
        with open(accounts_file, 'w', encoding='utf-8') as f:
            pass
    
    try:
        # Read all accounts
        with open(accounts_file, 'r', encoding='utf-8') as f:
            accounts = [line.strip() for line in f.readlines() if line.strip()]
        
        # If no accounts available, create a new mail account automatically
        if not accounts:
            log.warning(f"⚠️ No accounts available in {accounts_file}. Creating new mail account on-demand...")
            email_address, password = create_mail()
            
            if email_address and password:
                # Add the new account to accounts list
                account_line = f"{email_address}:{password}"
                accounts = [account_line]
                log.success(f"✅ Created new mail account on-demand: {email_address}")
            else:
                log.error("❌ Failed to create mail account. Please check your Mailcow API configuration in config.json")
                return None
        
        # Get first account and remove it from list
        account_line = accounts.pop(0)
        
        # Parse account
        if ":" in account_line:
            email, password = account_line.split(":", 1)
        else:
            email = account_line
            password = ""  # Will use email password from config or generate
        
        # Write remaining accounts back to file
        with open(accounts_file, 'w', encoding='utf-8') as f:
            if accounts:
                f.write('\n'.join(accounts) + '\n')
        
        # Append to used file
        os.makedirs(os.path.dirname(used_file) if os.path.dirname(used_file) else '.', exist_ok=True)
        with open(used_file, 'a', encoding='utf-8') as f:
            f.write(account_line + '\n')
        
        log.info(f"✅ Fetched account: {email}")
        return {"email": email, "password": password}
        
    except Exception as e:
        log.error(f"❌ Failed to fetch account from file: {e}")
        import traceback
        log.error(f"Traceback: {traceback.format_exc()}")
        return None
    
def verify(
    email_user,
    email_pass,
    subject_filter="Verify email address for Discord",
    timeout=100,
    interval=1
):
    imap= config.get("mail_imap", "")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            mail = imaplib.IMAP4_SSL(imap)
            mail.login(email_user, email_pass)
            mail.select("inbox")
            result, data = mail.search(None, "ALL")
            mail_ids = data[0].split()
            for i in reversed(mail_ids[-10:]):
                result, msg_data = mail.fetch(i, '(RFC822)')
                raw_email = msg_data[0][1]
                msg = email.message_from_bytes(raw_email)
                subject = msg.get("Subject", "")
                sender = msg.get("From", "")
                if subject_filter not in subject and "discord" not in sender.lower():
                    continue
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/html":
                            body = part.get_payload(decode=True).decode(errors="ignore")
                            soup = BeautifulSoup(body, "html.parser")
                            for a_tag in soup.find_all("a", href=True):
                                href = a_tag["href"]
                                if "click.discord.com/ls/click" in href:
                                    try:
                                        resolved = requests.get(href, allow_redirects=True, timeout=10)
                                        if "discord.com/verify" in resolved.url:
                                            mail.logout()
                                            return resolved.url
                                    except Exception as e:
                                        log.error(f"❌ Could not resolve Discord link: {e}")
                else:
                    body = msg.get_payload(decode=True).decode(errors="ignore")
                    match = re.search(r"https://click\\.discord\\.com/ls/click\\?[^\"'<>]+", body)
                    if match:
                        try:
                            resolved = requests.get(match.group(), allow_redirects=True, timeout=10)
                            if "discord.com/verify" in resolved.url:
                                mail.logout()
                                return resolved.url
                        except Exception as e:
                            log.error(f"❌ Could not resolve Discord link: {e}")
            mail.logout()
        except Exception as e:
            log.error(f"⚠️ IMAP error: {e}")
        time.sleep(interval)
    log.error("❌ No verification link found in time.")
    return None


async def check_verification_tab(tab, *, timeout_seconds: int = 120):
    """
    Poll a verification tab for success keywords and detect captcha presence.
    Returns True on success, False on timeout.
    """
    success_indicators = [
        "email verified", "verification complete", "successfully verified",
        "account verified", "continue to discord", "verification successful"
    ]
    captcha_selectors = [
        'iframe[src*="captcha"]', 'iframe[src*="hcaptcha"]', 'iframe[src*="recaptcha"]',
        'div[class*="captcha"]', '[data-testid="captcha"]', '.h-captcha'
    ]

    check_interval = 1
    captcha_notified = False
    for _ in range(timeout_seconds):
        try:
            page_text = await tab.evaluate('''(() => document.body?.innerText || "NO_TEXT_FOUND")()''')
            lower_text = page_text.lower()
            if any(ind in lower_text for ind in success_indicators):
                log.success("🎉 Email Verified Successfully!")
                return True
            if not captcha_notified:
                for selector in captcha_selectors:
                    try:
                        el = await tab.query_selector(selector)
                        if el:
                            send_notification("Elite Tokens", "⚠️ Please solve the CAPTCHA on the verification page!")
                            log.warning("⚠️ Captcha detected on verification page! Waiting for manual solve...")
                            captcha_notified = True
                            break
                    except Exception:
                        pass
        except Exception as e:
            log.warning(f"⚠️ Error while checking verification tab: {e}")
        await asyncio.sleep(check_interval)
    log.error("❌ Verification timed out.")
    return False

def send_notification(title, message):
    if not config.get("notify"):
        return
    try:
        notification = Notify()
        notification.application_name = "Elite Tokens"
        notification.title = title
        notification.message = message
        icon_path = config.get("notification_icon")
        if icon_path and os.path.isfile(icon_path):
            notification.icon = icon_path  
        notification.send()
    except Exception as e:
        log.error(f"❌ Notification error: {e}")

async def register_and_get_promo(is_last_instance=False):
    temp_profile_dir = tempfile.mkdtemp(prefix="chrome-profile-")
    driver = await uc.start(options={"user_data_dir": temp_profile_dir})
    try:
        tab = await driver.get("https://discord.com/register")
        await tab.wait_for_ready_state('complete')
        log.info("🕒 Loaded Register Page")
        account_data = fetch_account_from_file()
        if not account_data:
            log.error("❌ No accounts available.")
            return
        email = account_data["email"]
        email_password = account_data.get("password", "")  # Email account password for IMAP
        if email_password:
            discord_password = email_password
            log.debug("🔐 Using mailbox password for Discord login.")
        else:
            discord_password = generate_random_password()  # Fallback if no mailbox password is available
        log.info(f"✉️ Using {email}")
        username = generate_random_name()
        global_name = "nep ke Bouncer"
        email_input = await tab.select('input[name="email"]', timeout=120_000)
        if email_input: await email_input.send_keys(email)
        else:
            log.error("❌ Email input not found.")
            return
        global_name_input = await tab.select('input[name="global_name"]', timeout=120_000)
        if global_name_input: await global_name_input.send_keys(global_name)
        else:
            log.error("❌ Global name input not found.")
            return
        username_input = await tab.select('input[name="username"]', timeout=120_000)
        if username_input: await username_input.send_keys(username)
        else:
            log.error("❌ Username input not found.")
            return
        password_input = await tab.select('input[name="password"]', timeout=120_000)
        if password_input: await password_input.send_keys(discord_password)
        else:
            log.error("❌ Password input not found.")
            return
        month_input = await tab.select('div[aria-label="Month"]', timeout=120_000)
        if month_input:
            month = random.choice(months)
            await month_input.click(); await month_input.send_keys(month)
            await click_dropdown_option(tab, month)
        else:
            log.error("❌ Month input not found.")
            return
        day_input = await tab.select('div[aria-label="Day"]', timeout=120_000)
        if day_input:
            day = f"{random.randint(1, 28)}"
            await day_input.click(); await day_input.send_keys(day)
            await click_dropdown_option(tab, day)
        else:
            log.error("❌ Day input not found.")
            return
        year_input = await tab.select('div[aria-label="Year"]', timeout=120_000)
        if year_input:
            year = f"{random.randint(1995, 2005)}"
            await year_input.click(); await year_input.send_keys(year)
            await click_dropdown_option(tab, year)
        else:
            log.error("❌ Year input not found.")
            return
        submit_button = await tab.select('button[type="submit"]', timeout=120_000)
        if submit_button:
            await submit_button.mouse_click()
            log.info("✅ Submitted Registration Form")
        else:
            log.error("❌ Submit button not found.")
            return
        log.warning("⚠️ Please Solve Captcha Manually!")
        send_notification("Elite Tokens", "⚠️ Please solve the CAPTCHA!")
        for _ in range(300):
            try:
                current_url = await tab.evaluate("window.location.href")
                if "discord.com/channels/@me" in current_url:
                    log.success("🎉 Captcha successfully solved by the user!")
                    break
            except Exception as e:
                log.error(f"❌ Error while captcha verification - {e}")
            await asyncio.sleep(1)
        else:
            log.error("❌ CAPTCHA not solved or redirect failed.")
        verify_url = verify(email, email_password)
        log.info("✅ Email Verification link fetched!")
        if verify_url:
            await tab.evaluate(f'(() => {{ window.open("{verify_url}", "_blank"); return "ok"; }})()')
        else:
            log.error("❌ Could not find verification link in email.")
        tabs = driver.tabs
        verify_tab = tabs[-1] if tabs else tab
        verified = await check_verification_tab(verify_tab, timeout_seconds=120)
        if verified:
            close_chrome(temp_profile_dir)
            try:
                session = requests.Session()
                payload = {'login': email, 'password': discord_password}
                headers = {
                    'Content-Type': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                    'Origin': 'https://discord.com',
                    'Referer': 'https://discord.com/login'
                }
                response = session.post('https://discord.com/api/v9/auth/login', json=payload, headers=headers)
                try:
                    response_data = response.json()
                    if response.status_code == 200 and 'token' in response_data:
                        token = response_data['token']
                        ev_line = f'{email}:{discord_password}:{token}\n'
                        log.success(f"🎉 Fetched token {token[:25]}" + "***")
                        
                        # Create output directory if it doesn't exist
                        os.makedirs("output", exist_ok=True)
                        
                        # Save token only to output/tokens.txt
                        with open("output/tokens.txt", "a", encoding="utf-8") as f:
                            f.write(token + "\n")
                        log.info("Token saved to output/tokens.txt")
                        
                        # Save email:pass:token to output/full.txt
                        with open("output/full.txt", "a", encoding="utf-8") as f:
                            f.write(ev_line)
                        log.info("Full account info saved to output/full.txt")
                    else:
                        log.failure(f"❌ Failed to login to {email}. Error: {response_data}")
                except json.JSONDecodeError:
                    log.failure(f"❌ Failed to parse response for {email}. Response: {response.text}")
            except Exception as e:
                log.error(f"❌ Error getting token: {e}")
        else:
            log.error("❌ Email verification not detected in time.")
    except Exception as e:
        log.error(f"❌ register failed: {e}")
    finally:
        try:
            await driver.stop()
        except Exception as e:
            log.error(f"❌ Failed to stop browser: {e}")
        close_chrome(temp_profile_dir)
    try:
        if not is_last_instance and config.get("check_ratelimit"):
            wait_time = account_ratelimit()
            log.warning(f"⚠️ Rate limited — waiting {wait_time} seconds...")
            send_notification("Elite Tokens", f"⚠️ Ratelimited for {wait_time} seconds!")
            countdown_timer(wait_time)
        elif not is_last_instance and not config.get("check_ratelimit"):
            wait_time = config.get("limit")
            log.warning(f"⚠️ Waiting {wait_time} seconds...")
            send_notification("Elite Tokens", f"⚠️ Waiting {wait_time} seconds!")
            countdown_timer(wait_time)
    except Exception as e:
        log.error(f"❌ Failed to check rate limit: {e}")


banner = '''██╗  ██╗██╗   ██╗███████╗████████╗██╗     ███████╗    ██╗  ██╗ ██████╗ 
██║  ██║██║   ██║██╔════╝╚══██╔══╝██║     ██╔════╝    ██║  ██║██╔═══██╗
███████║██║   ██║███████╗   ██║   ██║     █████╗      ███████║██║   ██║
██╔══██║██║   ██║╚════██║   ██║   ██║     ██╔══╝      ██╔══██║██║▄▄ ██║
██║  ██║╚██████╔╝███████║   ██║   ███████╗███████╗    ██║  ██║╚██████╔╝
╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   ╚══════╝╚══════╝    ╚═╝  ╚═╝ ╚══▀▀═╝ 
                                                                       
'''
def print_gradient_text(text, start_color=(137, 207, 240), end_color=(25, 25, 112)):
    lines = text.split('\n')
    total_lines = len(lines)
    for i, line in enumerate(lines):
        if not line.strip():
            print(line)
            continue
        r = int(start_color[0] + (end_color[0] - start_color[0]) * i / total_lines)
        g = int(start_color[1] + (end_color[1] - start_color[1]) * i / total_lines)
        b = int(start_color[2] + (end_color[2] - start_color[2]) * i / total_lines)
        color_code = f"\033[38;2;{r};{g};{b}m"
        print(f"{color_code}{line}{Style.RESET_ALL}")            
cret = f'''[+] Creator - J E S T E R
[+] Credit - J E S T E R'''
def run_register_and_get_promo(is_last_instance=False):
    asyncio.run(register_and_get_promo(is_last_instance))

def ensure_accounts_available(count=5):
    """Ensure there are enough accounts in accounts.txt. Create mail accounts if needed."""
    accounts_file = "accounts.txt"
    
    # Create accounts.txt if it doesn't exist
    if not os.path.exists(accounts_file):
        with open(accounts_file, 'w', encoding='utf-8') as f:
            pass
    
    # Read existing accounts
    try:
        with open(accounts_file, 'r', encoding='utf-8') as f:
            existing_accounts = [line.strip() for line in f.readlines() if line.strip()]
    except Exception:
        existing_accounts = []
    
    # If we have fewer accounts than requested, create more
    if len(existing_accounts) < count:
        needed = count - len(existing_accounts)
        log.info(f"📧 Creating {needed} mail account(s) to ensure enough accounts are available...")
        created_mails = generate_mails(needed)
        
        if created_mails:
            # Append new accounts to accounts.txt
            with open(accounts_file, 'a', encoding='utf-8') as f:
                for email, password in created_mails:
                    f.write(f"{email}:{password}\n")
            log.success(f"✅ Created and saved {len(created_mails)} mail account(s)")
        else:
            log.warning("⚠️ Failed to create some mail accounts. Continuing with existing accounts...")
    
    return len(existing_accounts)

def main():
    multiprocessing.freeze_support()
    
    try:
        instance_count = 1
    except ValueError:
        log.warning("⚠️ Invalid input. Defaulting to 1.")
        instance_count = 1
    
    # Ask for number of Discord accounts to generate
    try:
        max_runs = int(input(Fore.CYAN + f"[{Fore.MAGENTA}?{Fore.CYAN}] Number of Discord accounts to generate (0 = infinite): "))
    except ValueError:
        log.warning("⚠️ Invalid input. Defaulting to 1 account.")
        max_runs = 1
    
    # Ensure we have enough mail accounts available
    if max_runs > 0:
        ensure_accounts_available(max_runs)
    else:
        # For infinite mode, ensure at least 5 accounts are available
        ensure_accounts_available(5)
    run_count = 0
    active_processes = []
    while True:
        active_processes = [p for p in active_processes if p.is_alive()]
        if len(active_processes) < instance_count and (max_runs == 0 or run_count < max_runs):
            run_count += 1
            log.info(f"🚀 Starting account #{run_count}")
            try:
                is_last = (max_runs != 0 and run_count == max_runs)
                p = multiprocessing.Process(target=run_register_and_get_promo, args=(is_last,))
                p.start()
                active_processes.append(p)
            except Exception as e:
                log.failure(f"❌ Failed to launch process: {e}")
        if max_runs and run_count >= max_runs and not active_processes:
            break
        time.sleep(1)
    for p in active_processes:
        p.join(timeout=300)
    log.success("🎉 All account generations completed!")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    print("\n")
    print_gradient_text(Center.XCenter(banner))
    print_gradient_text(Center.XCenter(cret))
    print("\n")
    if not config.get("check_ratelimit"):
        log.warning("⚠️ Ratelimit Handler is disabled at config.json.")
        tatelimit = config.get("limit")
        if tatelimit == 0:          
            log.warning("⚠️ Time Limit Is Also Not Enabled")
        else:
            log.info(f"⚠️ Time Limit Is Enabled for {tatelimit}seconds.")
    if not config.get("notify"):
        log.warning("⚠️ Notification Alert is disabled at config.json.")
    main()