import json
import os
import urllib.error
import urllib.request
from django.core.mail.backends.base import BaseEmailBackend


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        api_key = os.environ.get("BREVO_API_KEY", "").strip()
        sender_email = os.environ.get("EMAIL_HOST_USER", "").strip()
        if not api_key or not sender_email:
            print(f"[BREVO] SKIPPED: api_key_set={bool(api_key)}, sender_email={sender_email!r}", flush=True)
            return 0

        sent_count = 0
        for msg in email_messages:
            if not msg.to:
                continue
            payload = {
                "sender": {"name": "PARIKSHA PRO", "email": sender_email},
                "to": [{"email": addr} for addr in msg.to],
                "subject": msg.subject,
                "textContent": msg.body,
            }
            if getattr(msg, "alternatives", None):
                for content, mimetype in msg.alternatives:
                    if mimetype == "text/html":
                        payload["htmlContent"] = content
                        break

            req = urllib.request.Request(
                "https://api.brevo.com/v3/smtp/email",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "accept": "application/json",
                    "api-key": api_key,
                    "content-type": "application/json",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    body = resp.read().decode("utf-8", errors="ignore")
                    print(f"[BREVO] OK {resp.status} -> to={msg.to} | resp={body}", flush=True)
                    if 200 <= resp.status < 300:
                        sent_count += 1
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                print(f"[BREVO] HTTP ERROR {e.code} -> to={msg.to} | resp={err_body}", flush=True)
            except Exception as e:
                print(f"[BREVO] ERROR -> {e}", flush=True)
        return sent_count
