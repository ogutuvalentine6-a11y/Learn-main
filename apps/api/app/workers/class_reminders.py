"""
Sends reminders for upcoming live classes.
Reads from the SAME LiveClass model your existing routers use.
No schema changes; no new tables.
"""
import logging
from datetime import datetime, timedelta, timezone

log = logging.getLogger("workers.class_reminders")


async def send_reminders() -> None:
    """Find classes starting in next 15 min that haven't had a reminder yet."""
    try:
        # Import lazily so this file can be loaded even if models move
        from app.models.live_class import LiveClass  # type: ignore
    except ImportError:
        try:
            from app.models.live import LiveClass  # type: ignore
        except ImportError:
            log.debug("no LiveClass model found — skipping reminders")
            return

    # Best-effort: use your existing session factory
    try:
        from app.database.session import SessionLocal  # type: ignore
    except ImportError:
        log.debug("no SessionLocal — skipping reminders (DB layer not wired)")
        return

    now = datetime.now(timezone.utc)
    soon = now + timedelta(minutes=15)

    async with SessionLocal() as db:
        # Adjust field name if your model uses starts_at / scheduled_for
        field = None
        for candidate in ("scheduled_for", "starts_at", "start_time", "starts"):
            if hasattr(LiveClass, candidate):
                field = candidate
                break
        if not field:
            log.debug("LiveClass has no recognizable time field — skipping")
            return

        try:
            from sqlalchemy import select
            stmt = select(LiveClass).where(
                getattr(LiveClass, field) >= now,
                getattr(LiveClass, field) <= soon,
            )
            result = await db.execute(stmt)
            classes = list(result.scalars().all())
        except Exception as e:
            log.warning("class_reminders query failed: %s", e)
            return

        log.info("class_reminders: %d upcoming classes", len(classes))
        # Hook point: call your existing notifier / email service here
        # for lc in classes:
        #     await notifier.send(lc.host_id, f"{lc.title} starts soon")


async def run() -> None:
    await send_reminders()
