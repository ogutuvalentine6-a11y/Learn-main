"""
Minimal in-process background scheduler.
No external deps (no celery, no redis). Runs an asyncio loop that
ticks every N seconds and executes registered jobs.

Upgrade path (when you scale): swap this module for celery / arq /
rq without changing any registered job signature.
"""
import asyncio
import logging
from dataclasses import dataclass
from typing import Awaitable, Callable

log = logging.getLogger("workers")


@dataclass
class Job:
    name: str
    interval_seconds: int
    fn: Callable[[], Awaitable[None]]
    last_run: float = 0.0


class Scheduler:
    def __init__(self) -> None:
        self._jobs: list[Job] = []
        self._task: asyncio.Task | None = None
        self._running = False

    def register(self, job: Job) -> None:
        self._jobs.append(job)
        log.info("registered job: %s every %ss", job.name, job.interval_seconds)

    async def _tick(self) -> None:
        loop = asyncio.get_event_loop()
        while self._running:
            now = loop.time()
            for job in self._jobs:
                if now - job.last_run >= job.interval_seconds:
                    job.last_run = now
                    try:
                        await job.fn()
                    except Exception as e:
                        log.exception("job %s failed: %s", job.name, e)
            await asyncio.sleep(5)

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        try:
            self._task = asyncio.get_event_loop().create_task(self._tick())
            log.info("scheduler started with %d jobs", len(self._jobs))
        except RuntimeError:
            log.warning("no running loop — scheduler will not start")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass


scheduler = Scheduler()
