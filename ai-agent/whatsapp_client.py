"""WhatsApp messaging via Twilio API."""
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM

def send_message(to_number: str, body: str) -> str:
    """
    Send a WhatsApp message via Twilio.
    to_number: E.164 format, e.g. +1234567890 (Twilio will add whatsapp: prefix).
    Returns "OK" or error string.
    """
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        return "Error: TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be set in .env"
    if not TWILIO_WHATSAPP_FROM:
        return "Error: TWILIO_WHATSAPP_FROM must be set (e.g. whatsapp:+14155238886)"

    try:
        from twilio.rest import Client
    except ImportError:
        return "Error: twilio not installed. Run: pip install twilio"

    to = to_number if to_number.startswith("whatsapp:") else f"whatsapp:{to_number}"
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(body=body, from_=TWILIO_WHATSAPP_FROM, to=to)
        return "OK"
    except Exception as e:
        return f"Error: {str(e)}"
