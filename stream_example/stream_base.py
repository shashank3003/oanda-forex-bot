

from collections.abc import Callable, Iterable, Mapping
import threading
from typing import Any

from infrastructure.log_wrapper import LogWrapper


class StreamBase(threading.Thread):
    
    def __init__(self, shared_prices, shared_prices_events, shared_lock: threading.Lock, logname):
        super().__init__()
        self.shared_prices = shared_prices
        self.shared_prices_events = shared_prices_events
        self.shared_lock = shared_lock
        self.log = LogWrapper(logname)

    def log_msg(self, msg, error = False):
        if error:
            self.log.logger.error(msg)
        else:
            self.log.logger.debug(msg)
        