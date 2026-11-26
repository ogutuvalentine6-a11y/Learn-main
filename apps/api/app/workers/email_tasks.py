"""Thin wrapper that delegates to your existing email service if present."""
import logging

log = logging.getLogger("workers.email")


async def send(to: str, subject: str, body: str) -> None:
    try:
        from app.services.email_service import send_email  # type: ignore
        await send_email(to=to, subject=subject, body=body)
        return
    except ImportError:
        pass
    except Exception as e:
        log.warning("email_service.send_email failed: %s", e)
    log.info("[email-mock] %s — %s", to, subject)
