# 📬 Email Attachment Blocklist Tester

A Python CLI tool for testing which file extensions are blocked by a target mail server.  
It sends individual emails with file attachments — one per extension — via **Brevo SMTP**, allowing you to audit the inbound filtering rules of any email server.

---

## 🚀 Use Case

Security teams and sysadmins often need to verify which file types are blocked by their mail gateway (e.g., Exchange, Proofpoint, Google Workspace).  
This tool automates that process by:

1. Reading a list of file extensions from a text file
2. Sending one email per extension with a dummy attachment
3. Letting you inspect the target inbox to see which emails arrived (and which were silently dropped)

---

## 📋 Requirements

- Python 3.10+
- A free [Brevo](https://brevo.com) account (for SMTP relay)
- A target inbox you control (ProtonMail, Gmail, or your organization's address)

### Install dependencies

No external packages required — uses Python's standard library only (`smtplib`, `email`, `pathlib`).

```bash
python --version  # Must be 3.10+
```

---

## ⚙️ Setup

### 1. Create a Brevo account

1. Sign up at [brevo.com](https://brevo.com) (free tier: 300 emails/day)
2. Go to **Settings → Senders & IP** → Add and verify your sender address
3. Go to **Settings → SMTP & API** → Generate an **SMTP Key**

### 2. Prepare your extensions file

Create a plain text file (e.g., `extensions.txt`) with one extension per line:

```
exe
bat
cmd
ps1
vbs
js
jar
zip
docx
pdf
```

Lines starting with `.` are handled automatically (`.exe` and `exe` are both valid).

---

## ▶️ Usage

```bash
python blocklist_tester.py
```

The script will prompt you interactively:

```
==================================================
       Blocklist Tester — Configuration
==================================================

  Extensions file path (e.g. extensions.txt): extensions.txt
  Brevo login email:                           you@example.com
  Brevo SMTP Key:                              xsmtpsib-xxxxxxxx...
  Verified sender address (Brevo):             you@example.com
  Recipient address:                           target@yourdomain.com
  Delay between emails in seconds (default 1): 1
```

### Example output

```
  Loaded 10 extensions: .exe, .bat, .cmd, .ps1, .vbs, .js, .jar, .zip, .docx, .pdf

  Connected to Brevo SMTP
  ─────────────────────────────────────────────
  [SENT]   .exe
  [SENT]   .bat
  [FAILED] .ps1 -> (550 rejected by remote server)
  [SENT]   .vbs
  ...

  =============================================
  Summary: 9 sent, 1 failed

  Sent (9):
    + .exe
    + .bat
    ...

  Failed to send (1):
    - .ps1

  Check your inbox (and Spam folder) to see
  which extensions were blocked by the target server.
```

---

## 🔍 Interpreting Results

| Status | Meaning |
|--------|---------|
| `[SENT]` | Brevo accepted and relayed the email — check if it arrived at the target inbox |
| `[FAILED]` | The target server rejected the email at SMTP level (hard block) |
| Sent but not in inbox | The target server silently dropped or quarantined the email (soft block) |
| Sent but landed in Spam | The server accepted the email but flagged it — not a file-type block |

> **Tip:** The most important signal is what's **missing from the inbox**, not just what failed at send time. Cross-reference `[SENT]` emails against what actually arrived.

---

## ⚠️ Important Notes

- **Authorization**: Only test mail servers you own or have explicit permission to test. Sending unsolicited test emails may violate your mail provider's terms of service.
- **Rate limiting**: The default 1-second delay between emails (~60/min) is safe for Brevo's free tier and avoids triggering spam filters on the receiving end.
- **Gmail as target**: Gmail aggressively blocks certain extensions (`.exe`, `.js`, etc.) before delivery. For more accurate results, use a corporate mail server or ProtonMail as the target.
- **Brevo free tier**: Limited to 300 emails/day — more than enough for a typical extension list.

---

## 📁 Project Structure

```
.
├── blocklist_tester.py   # Main script
├── extensions.txt        # Your list of extensions to test
└── README.md
```

---

## 📄 License

MIT — free to use, modify, and distribute.
