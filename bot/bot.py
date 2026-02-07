from api.oanda_api import OandaApi
from bot.candle_manager import CandleManager
from bot.technicals_manager import get_trade_decision
from bot.trade_manager import place_trade
from infrastructure.log_wrapper import LogWrapper
import json
import time

from models.trade_settings import TradeSettings
from constants.defs import BUY, SELL, NONE

class Bot:
    ERROR_LOGS = 'error'
    MAIN_LOGS = 'main'
    GRANULARITY = 'M1'
    SLEEP = 3

    def __init__(self):
        self.load_settings()
        self.setup_logs()

        self.api = OandaApi()
        self.candle_manager = CandleManager(self.api, self.trade_settings, self.log_msg, Bot.GRANULARITY)

    def load_settings(self):
        with open('./bot/settings.json', 'r') as f:
            settings = json.loads(f.read())
            self.trade_settings = { k: TradeSettings(v, k) for k, v in settings['pairs'].items() }
            self.trade_risk = settings['trade_risk']

    def setup_logs(self):
        self.logs = {}
        self.logs[Bot.ERROR_LOGS] = LogWrapper(Bot.ERROR_LOGS)
        self.logs[Bot.MAIN_LOGS] = LogWrapper(Bot.MAIN_LOGS)

        for k in self.trade_settings.keys():
            self.logs[k] = LogWrapper(k)
            self.log_msg(f'{self.trade_settings[k]}', k)
        self.log_to_main(f'Bot started with {TradeSettings.settings_to_str(self.trade_settings)}')


    def log_msg(self, msg, key):
        self.logs[key].logger.debug(msg)

    def log_to_main(self, msg):
        self.log_msg(msg, Bot.MAIN_LOGS)

    def log_to_error(self, msg):
        self.log_msg(msg, Bot.ERROR_LOGS)

    def process_candles(self, triggered):
        if len(triggered) == 0:
            return
        
        self.log_to_main(f'process_candles triggered: {triggered}\n')
        for pair in triggered:
            last_time = self.candle_manager.timings[pair].last_candle
            decision = get_trade_decision(last_time, pair, Bot.GRANULARITY, self.api,
                                          self.trade_settings[pair], self.log_msg)

            if  decision is not None and decision.signal != NONE:
                self.log_to_main(f'Place trade: {decision}\n')
                self.log_msg(f'Place trade: {decision}\n', decision.pair)
                place_trade(decision, self.api, self.log_msg, self.log_to_error, self.trade_risk)

    def run(self):
        while True:
            try:
                self.process_candles(self.candle_manager.update_timings())
                time.sleep(Bot.SLEEP)
            except Exception as e:
                self.log_to_error(f'CRASH {e}')
                break