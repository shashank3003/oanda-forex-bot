from queue import Queue
import random
import threading
import time
from stream_example.stream_base import StreamBase


class PriceProcessor(StreamBase):
    def __init__(self, shared_prices, shared_prices_events, shared_lock: threading.Lock, logname, pair, work_queue: Queue):
        super().__init__(shared_prices, shared_prices_events, shared_lock, logname)
        self.pair = pair
        self.work_queue = work_queue

    def process_price(self):
        price = None
        try:
            self.shared_lock.acquire()
            price = self.shared_prices[self.pair]
        except Exception as e:
            self.log_msg(f'CRASHED: {e}', True)
        finally:
            self.shared_lock.release()

        if price is None:
            self.log_msg('NO PRICE', True)
        else:
            self.log_msg(f'Found Price: {price}')
            time.sleep(random.randint(2, 5))
            self.log_msg(f'Done processing price: {price}')

            if random.randint(0, 4) == 3:
                self.log_msg(f"Adding work to queue: {price}")
                self.work_queue.put(price)

    def run(self):
        while True:
            self.shared_prices_events[self.pair].wait()
            self.process_price()
            self.shared_prices_events[self.pair].clear()