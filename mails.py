import imaplib
import email
import re
import time
import requests
import random
import string
import json
import os


def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Fallback to default config if file doesn't exist
        return {
            "mailcow_api_url": "https://mail.racoons.shop",
            "mailcow_api_key": "85F969-6C2F25-BB798C-A95C0D-089635",
            "mailcow_domain": "racoons.shop"
        }


def generate_random_string(length):
    """Generate a random string of specified length"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


# Load configuration
config = load_config()
MAILCOW_API_URL = config.get("mailcow_api_url", "https://mail.racoons.shop").rstrip('/')
MAILCOW_API_KEY = config.get("mailcow_api_key", "85F969-6C2F25-BB798C-A95C0D-089635")
MAILCOW_DOMAIN = config.get("mailcow_domain", "racoons.shop")
IMAP_ADDRESS = MAILCOW_API_URL.replace("https://", "").replace("http://", "")


def create_mail(EMAIL=None, PASSWORD=None):
    """Create a new mailbox using Mailcow API"""
    try:
        local_part = EMAIL.split("@")[0] if EMAIL and "@" in EMAIL else generate_random_string(random.randint(6, 15))
        email_address = f"{local_part}@{MAILCOW_DOMAIN}"
        password = PASSWORD if PASSWORD else "".join(random.choices(string.ascii_letters + string.digits + "!@#$%", k=16))
        
        headers = {
            "X-API-Key": MAILCOW_API_KEY,
            "Content-Type": "application/json"
        }
        
        payload = {
            "active": "1",
            "domain": MAILCOW_DOMAIN,
            "local_part": local_part,
            "name": generate_random_string(random.randint(8, 12)),
            "password": password,
            "password2": password,
            "quota": "1024",
            "force_pw_update": "0",
            "sogo_access": "1"
        }
        
        response = requests.post(
            f"{MAILCOW_API_URL}/api/v1/add/mailbox",
            headers=headers,
            json=payload,
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            if result and len(result) > 0 and result[0].get("type") == "success":
                # Save to mails.txt
                save_mail_to_file(email_address, password)
                return email_address, password
            else:
                error_msg = result[0].get("msg", "Unknown error") if result and len(result) > 0 else "Unknown error"
                if "already exists" in error_msg.lower():
                    # Retry with new email
                    new_local = generate_random_string(random.randint(6, 15))
                    return create_mail(f"{new_local}@{MAILCOW_DOMAIN}", None)
                else:
                    return None, None
        else:
            return None, None
            
    except Exception as e:
        print(f"Error creating mailbox: {e}")
        return None, None


def fetch_emails_imap(EMAIL, PASSWORD, max_emails=None):
    """Fetch emails from IMAP server"""
    emails_data = []
    imap = None
    
    try:
        imap = imaplib.IMAP4_SSL(IMAP_ADDRESS, 993)
        imap.login(EMAIL, PASSWORD)
        imap.select("INBOX")
        
        status, messages = imap.search(None, "ALL")
        if status == "OK" and messages[0]:
            mail_ids = messages[0].split()
            
            # Limit number of emails if specified
            if max_emails:
                mail_ids = mail_ids[-max_emails:] if len(mail_ids) > max_emails else mail_ids
            
            for mail_id in mail_ids:
                try:
                    status, msg_data = imap.fetch(mail_id, "(RFC822)")
                    raw_email = msg_data[0][1]
                    msg = email.message_from_bytes(raw_email)
                    
                    # Extract email details
                    email_from = msg.get("From", "")
                    email_subject = msg.get("Subject", "")
                    email_date = msg.get("Date", "")
                    
                    # Extract body
                    body = None
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition") or "").lower():
                                body = part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="replace")
                                break
                        if not body:
                            for part in msg.walk():
                                if part.get_content_type() == "text/html":
                                    body = part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="replace")
                                    break
                    else:
                        body = msg.get_payload(decode=True).decode(msg.get_content_charset() or "utf-8", errors="replace")
                    
                    emails_data.append({
                        "from": email_from,
                        "subject": email_subject,
                        "date": email_date,
                        "body": body or ""
                    })
                except Exception as e:
                    print(f"Error processing email {mail_id}: {e}")
                    continue
        
    except Exception as e:
        print(f"IMAP error: {e}")
    
    finally:
        if imap:
            imap.logout()
    
    return emails_data


def save_mail_to_file(email_address, password):
    """Save email and password to mails.txt"""
    try:
        with open("mails.txt", "a", encoding="utf-8") as f:
            f.write(f"{email_address}:{password}\n")
            f.flush()
            os.fsync(f.fileno())
    except Exception as e:
        print(f"Error saving to mails.txt: {e}")


def generate_mails(count=1):
    """Generate multiple mailboxes and save them to mails.txt"""
    generated_mails = []
    
    for i in range(count):
        email_address, password = create_mail()
        if email_address and password:
            generated_mails.append((email_address, password))
            print(f"Generated mail {i+1}/{count}: {email_address}")
        else:
            print(f"Failed to generate mail {i+1}/{count}")
        time.sleep(0.5)  # Small delay to avoid rate limiting
    
    return generated_mails


def get_emails_from_mailbox(email_address, password, max_emails=None):
    """Get emails from a specific mailbox using IMAP"""
    emails = fetch_emails_imap(email_address, password, max_emails)
    return emails


if __name__ == "__main__":
    # Ask user for amount of emails to generate
    try:
        count = int(input("Enter the number of emails to generate: "))
        if count <= 0:
            print("Please enter a positive number.")
            exit(1)
    except ValueError:
        print("Invalid input. Please enter a valid number.")
        exit(1)
    
    print(f"\nGenerating {count} mailboxes...")
    mails = generate_mails(count)
    print(f"\nGenerated {len(mails)} mailboxes")
    print("All mails saved to mails.txt")
    
    # Example: Fetch emails from first generated mailbox
    if mails:
        email_addr, email_pass = mails[0]
        print(f"\nFetching emails from {email_addr}...")
        emails = get_emails_from_mailbox(email_addr, email_pass, max_emails=10)
        print(f"Found {len(emails)} emails")

