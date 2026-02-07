from queue import Queue
import threading
import time

from infrastructure.log_wrapper import LogWrapper


class WorkProcessor(threading.Thread):
    def __init__(self, work_queue: Queue) -> None:
        super().__init__()
        self.work_queue = work_queue
        self.log = LogWrapper('WorkProcessor')
    def run(self):
        while True:
            work = self.work_queue.get()
            self.log.logger.debug(f"New Work {work}")
            time.sleep(7)