import json
from queue import Queue
import threading
import time

from stream_example.stream_prices import PriceStreamer
from stream_example.stream_processor import PriceProcessor
from stream_example.stream_worker import WorkProcessor



def load_settings():
    with open('./bot/settings.json', 'r') as f:
        return json.loads(f.read())

def run_price_stream():
    pass

def run_streamer():
    settings = load_settings()

    shared_prices = {}
    shared_prices_events = {}
    shared_lock = threading.Lock()
    work_queue: Queue = Queue()

    for p in settings['pairs'].keys():
        shared_prices[p] = {}
        shared_prices_events[p] = threading.Event()

    threads = []

    price_streamer_thread = PriceStreamer(shared_prices, shared_prices_events, shared_lock)
    price_streamer_thread.daemon = True
    threads.append(price_streamer_thread)
    price_streamer_thread.start()

    work_queue_thread = WorkProcessor(work_queue)
    work_queue_thread.daemon = True
    threads.append(work_queue_thread)
    work_queue_thread.start()

    for p in settings['pairs'].keys():
        process_t = PriceProcessor(shared_prices, shared_prices_events, shared_lock,
                                    f'PriceStreamer_{p}', p, work_queue)
        process_t.daemon = True
        threads.append(process_t)
        process_t.start()

    try:
        while True:
            time.sleep(.5)
    except KeyboardInterrupt:
        print('KeyboardInterrupt exiting.....')