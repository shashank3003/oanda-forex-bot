import json
import threading
from timeit import default_timer as timer
import pandas as pd
import requests
import constants.defs as defs
from infrastructure.log_wrapper import LogWrapper
from models.live_api_price import LiveApiPrice
from stream_example.stream_base import StreamBase

STREAM_URL = 'https://stream-fxpractice.oanda.com/v3'

class PriceStreamer(StreamBase):
    LOG_FREQUENCY = 2

    def __init__(self, shared_prices, shared_prices_events, shared_lock: threading.Lock):
        super().__init__(shared_prices, shared_prices_events, shared_lock, 'PriceStreamer')
        self.pairs_list = shared_prices.keys()

    def update_prices(self, live_price: LiveApiPrice):
        try:
            self.shared_lock.acquire()
            self.shared_prices[live_price.instrument] = live_price
            self.fire_new_price_event(live_price.instrument)
        except Exception as e:
            self.log_msg(f'Exception: {e}', True)
        finally:
            self.shared_lock.release()

    def fire_new_price_event(self, inst):
        if self.shared_prices_events[inst].is_set() == False:
            self.shared_prices_events[inst].set()

    def log_prices(self):
        self.log_msg(f'\n{pd.DataFrame.from_dict([v.get_dict() for _, v in self.shared_prices.items()])}')

    def run(self):
        URL = f'{STREAM_URL}/accounts/{defs.ACCOUNT_ID}/pricing/stream'
        start = timer() - PriceStreamer.LOG_FREQUENCY + 10

        params = dict(
            instruments=','.join(self.pairs_list)
        )

        res = requests.get(URL, params=params, headers=defs.SECURE_HEADER, stream=True)

        for stream in res.iter_lines():

            if stream:
                price = json.loads(stream.decode('utf-8'))
                if 'instrument' in price:
                    self.update_prices(LiveApiPrice(price))

                    if timer() - start > PriceStreamer.LOG_FREQUENCY:
                        # print(LiveApiPrice(price).get_dict())
                        self.log_prices()
                        start = timer()