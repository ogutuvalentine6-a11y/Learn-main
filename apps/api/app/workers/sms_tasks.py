import logging

log = logging.getLogger("workers.sms")


async def send(to: str, body: str) -> None:
    log.info("[sms-mock] %s — %s", to, body[:120])
