import math
import os
from pathlib import Path
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

PUSHOVER_URL = "https://api.pushover.net/1/messages.json"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

class NotificationError(RuntimeError):
    pass
class MessagingAgent:
    def __init__(self):
        # Read the .env
        load_dotenv(ENV_FILE)
        self.user = os.getenv("PUSHOVER_USER","").strip() 
        self.token = os.getenv("PUSHOVER_TOKEN","").strip()

    def push(self,message, *,title="Price Predictor",url= None):
        if not self.user or not self.token:
            raise NotificationError(
                "Add PUSHOVER_USER and PUSHOVER_TOKEN to .env, "
                "then restart the app."

            )
        if not message.strip() or len(message) > 1024 or len(title) > 250:
            raise NotificationError("Use a message of 1–1024 characters and a title of at most 250.")

        payload = {
            "user": self.user,
            "token": self.token,
            "title": title,
            "message": message,
        }
        if url:
            url = url.strip()
            if url.startswith("wwww."):
                url = "https://" + url 
            try:
                parts = urlsplit(url)
            except ValueError:
                #from None tells Python to hide the original error from the displayed traceback and show your custom error instead.
                raise NotificationError("The deal link is invalid.") from None
            if (
                parts.scheme not in ("http","https") or not parts.hostname 
                or parts.username is not None or parts.password is not None
                or any(char.isspace() for char in url) or len(url) > 512
            ):
                raise NotificationError("Use a valid HTTP or HTTPS deal link of at most 512 characters.")
            payload.update(url=url,url_title = "Open deal")

        try:
            response = requests.post( 
                PUSHOVER_URL,data = payload,timeout=(5,15),allow_redirects= False
            )
        except requests.RequestException:
            raise NotificationError( 
                "Could not confirm the send. Check your connection and phone before retrying."
            ) from None
        
        if response.status_code == 429:
            raise NotificationError("Pushover's message limit was reached. Check your account quota.")
        if 400 <= response.status_code < 500:
            raise NotificationError(
                "Pushover rejected the request. Check the user key, app token and registered device."
            )
        if response.status_code != 200:
            raise NotificationError(
                f"Pushover returned HTTP {response.status_code}. Check your phone before retrying."
            )
        try:
            result = response.json()
        except ValueError:
            raise NotificationError("Unexpected Pushover response. Check your phone before retrying.") from None
        if not isinstance(result, dict) or result.get("status") != 1:
            raise NotificationError("Pushover did not confirm the notification. Check your account.")
        return "Pushover accepted the notification. Check your phone."
    def notify(self, description, price, estimate=None, url=None, *, sample=False):
        """Format the selected offer. An estimate is optional and is never a retail price."""
        description = " ".join(description.split())
        if not description:
            raise NotificationError("Select a deal with a product description.")
        if not math.isfinite(price) or price <= 0:
            raise NotificationError("The offer must have a positive price.")

        title = "Sample deal | Price Predictor" if sample else "Deal | Price Predictor"
        lines = [f"Offer: ${price:,.2f} USD"]
        if estimate is not None:
            if not math.isfinite(estimate) or estimate <= 0:
                raise NotificationError("The estimate must be a positive number.")
            lines.append(f"Model estimate: ${estimate:,.2f} USD")
            difference = round(estimate - price, 2)
            if difference == 0:
                lines.append("The offer matches the estimate.")
            else:
                direction = "below" if difference > 0 else "above"
                lines.append(f"Offer is ${abs(difference):,.2f} {direction} the estimate.")

        if sample:
            lines.insert(0, "TEST ONLY — sample data")
            url = None  # Sample URLs are placeholders.
        # Keep all prices visible even when the product description is long.
        details = "\n" + "\n".join(lines)
        limit = 1024 - len(details)
        if len(description) > limit:
            description = description[:limit - 1].rstrip() + "…"
        return self.push(description + details,title= title,url = url)

