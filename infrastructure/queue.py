import asyncio
from typing import Callable, Any
from infrastructure.logging import logger

class TaskQueue:
    """
    In-memory async task queue. 
    For production, replace with Celery or Redis List based queue.
    """
    def __init__(self):
        self.queue = asyncio.Queue()
        self.worker_task = None

    async def start_worker(self):
        self.worker_task = asyncio.create_task(self._worker())
        logger.info("Task queue worker started.")

    async def _worker(self):
        while True:
            func, args, kwargs = await self.queue.get()
            try:
                if asyncio.iscoroutinefunction(func):
                    await func(*args, **kwargs)
                else:
                    func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Error executing task: {e}")
            finally:
                self.queue.task_done()

    async def enqueue(self, func: Callable, *args: Any, **kwargs: Any):
        await self.queue.put((func, args, kwargs))
        logger.debug(f"Task enqueued: {func.__name__}")

# Global instance
task_queue = TaskQueue()
