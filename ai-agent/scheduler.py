"""Daily message scheduler. Runs in background and persists across restarts."""
import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config import DATA_DIR
from scheduler_store import get_all
from gemini_client import chat as gemini_chat
from discord_client import send_message_sync as discord_send
from whatsapp_client import send_message as whatsapp_send

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler(timezone=timezone.utc)


def _run_scheduled_jobs():
    """Check all schedules and send if it's their time (hour:minute match in UTC)."""
    now = datetime.now(timezone.utc)
    current_time = now.strftime("%H:%M")
    for s in get_all():
        if not s.get("enabled", True):
            continue
        if s["time_utc"] != current_time:
            continue
        platform = s["platform"]
        target = s["target"]
        template = s.get("message_template", "")
        use_ai = s.get("use_ai", True)
        if use_ai and not template:
            template = gemini_chat(
                "Generate a short, friendly one-to-three sentence message I could send to a friend "
                "as a daily check-in. Do not use quotes or labels, just the message body."
            )
        elif use_ai and template:
            template = gemini_chat(
                f"Rewrite this as a short friendly message to a friend (one to three sentences): {template}"
            )
        if platform == "discord":
            result = discord_send(target, template)
        elif platform == "whatsapp":
            result = whatsapp_send(target, template)
        else:
            result = f"Unknown platform: {platform}"
        logger.info("Scheduled message %s -> %s: %s", platform, target, result)


def start_scheduler():
    """Schedule the job to run every minute (then we filter by time_utc)."""
    scheduler.add_job(_run_scheduled_jobs, CronTrigger(minute="*", timezone=timezone.utc))
    scheduler.start()
    logger.info("Scheduler started (UTC).")


def stop_scheduler():
    scheduler.shutdown(wait=False)
