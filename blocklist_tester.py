import smtplib
import time
from email.message import EmailMessage
from pathlib import Path


def get_extensions_from_file(file_path: str) -> list[str]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extensions = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            ext = line.strip().lstrip(".")
            if ext:
                extensions.append(ext)

    if not extensions:
        raise ValueError("File is empty or contains no valid extensions")

    return extensions


def get_user_input() -> dict:
    print("=" * 50)
    print("       Blocklist Tester — Configuration")
    print("=" * 50)

    config = {}

    config["extensions_file"] = input("\n  Extensions file path (e.g. extensions.txt): ").strip()
    config["smtp_user"]       = input("  Brevo login email:                          ").strip()
    config["smtp_password"]   = input("  Brevo SMTP Key:                             ").strip()
    config["sender"]          = input("  Verified sender address (Brevo):            ").strip()
    config["receiver"]        = input("  Recipient address:             ").strip()

    delay_input = input("  Delay between emails in seconds (default 1): ").strip()
    config["delay"] = float(delay_input) if delay_input else 1.0

    print()
    return config


def run_test(config: dict, extensions: list[str]):
    results = {"sent": [], "failed": []}

    smtp_server = "smtp-relay.brevo.com"
    smtp_port   = 587

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(config["smtp_user"], config["smtp_password"])
            print(f"  Connected to Brevo SMTP\n{'─' * 45}")

            for ext in extensions:
                msg = EmailMessage()
                msg["Subject"] = f"Security Test - Extension: .{ext}"
                msg["From"]    = config["sender"]
                msg["To"]      = config["receiver"]
                msg.set_content(f"Testing whether the target server blocks .{ext} attachments.")
                msg.add_attachment(
                    b"This is a test content",
                    maintype="application",
                    subtype="octet-stream",
                    filename=f"test_file.{ext}",
                )

                try:
                    server.send_message(msg)
                    print(f"  [SENT]   .{ext}")
                    results["sent"].append(ext)
                except Exception as e:
                    print(f"  [FAILED] .{ext} -> {e}")
                    results["failed"].append(ext)

                time.sleep(config["delay"])

    except Exception as e:
        print(f"\n  [ERROR] Connection failed: {e}")
        return

    print(f"\n{'=' * 45}")
    print(f"  Summary: {len(results['sent'])} sent, {len(results['failed'])} failed")

    if results["sent"]:
        print(f"\n  Sent ({len(results['sent'])}):")
        for ext in results["sent"]:
            print(f"    + .{ext}")

    if results["failed"]:
        print(f"\n  Failed to send ({len(results['failed'])}):")
        for ext in results["failed"]:
            print(f"    - .{ext}")

    print("\n  Check your inbox (and Spam folder) to see")
    print("  which extensions were blocked by the target server.")


def main():
    try:
        config = get_user_input()
        extensions = get_extensions_from_file(config["extensions_file"])
        print(f"  Loaded {len(extensions)} extensions: {', '.join('.' + e for e in extensions)}\n")
        run_test(config, extensions)
    except (FileNotFoundError, ValueError) as e:
        print(f"\n  [ERROR] {e}")


if __name__ == "__main__":
    main()
