"""Fan-out helper — respects any notification service your project has."""
import logging

log = logging.getLogger("workers.notify")


async def notify_user(user_id: int, title: str, body: str) -> None:
    try:
        from app.services.notifier import notify  # type: ignore
        await notify(user_id=user_id, title=title, body=body)
        return
    except ImportError:
        pass
    except Exception as e:
        log.warning("notifier.notify failed: %s", e)
    log.info("[notify-mock] user=%s — %s: %s", user_id, title, body[:100])
