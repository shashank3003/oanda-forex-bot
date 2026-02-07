from api.oanda_api import OandaApi
from models.candle_timing import CandleTiming




class CandleManager:

    def __init__(self, api: OandaApi, trade_settings, log_msg, granularity):
        self.api = api
        self.trade_settings = trade_settings
        self.log_msg = log_msg
        self.granularity = granularity
        self.pair_list = list(self.trade_settings.keys())
        self.timings = { p: CandleTiming(api.get_last_completed_candle(p, granularity)) for p in self.pair_list }

        for pair, last_candle in self.timings.items():
            self.log_msg(f'CandleManager() init {last_candle}', pair)


    def update_timings(self):
        triggered = []

        for pair in self.pair_list:
            current = self.api.get_last_completed_candle(pair, self.granularity)

            if current is None:
                self.log_msg('CandleManager() candle fetch failed', pair)
                continue

            self.timings[pair].is_ready = False
            if current > self.timings[pair].last_candle:
                self.timings[pair].is_ready = True
                self.timings[pair].last_candle = current
                triggered.append(pair)
                self.log_msg(f'\nCandleManager() new candle: {self.timings[pair]}', pair)
        
        return triggered

            
            