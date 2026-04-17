from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod

from app.domain.models import JobUpdate


class JobEventPublisher(ABC):
    @abstractmethod
    async def publish(self, update: JobUpdate) -> None:
        raise NotImplementedError

    @abstractmethod
    async def subscribe(self, job_id: str) -> asyncio.Queue[JobUpdate]:
        raise NotImplementedError

    @abstractmethod
    async def unsubscribe(self, job_id: str, queue: asyncio.Queue[JobUpdate]) -> None:
        raise NotImplementedError


class InMemoryJobEventPublisher(JobEventPublisher):
    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue[JobUpdate]]] = {}

    async def publish(self, update: JobUpdate) -> None:
        for queue in self._subscribers.get(update.job_id, []):
            await queue.put(update)

    async def subscribe(self, job_id: str) -> asyncio.Queue[JobUpdate]:
        queue: asyncio.Queue[JobUpdate] = asyncio.Queue()
        self._subscribers.setdefault(job_id, []).append(queue)
        return queue

    async def unsubscribe(self, job_id: str, queue: asyncio.Queue[JobUpdate]) -> None:
        subscribers = self._subscribers.get(job_id)
        if not subscribers:
            return
        if queue in subscribers:
            subscribers.remove(queue)
        if not subscribers:
            self._subscribers.pop(job_id, None)
