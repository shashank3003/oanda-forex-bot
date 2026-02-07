import datetime as dt

class CandleTiming:

    def __init__(self, last_candle) -> None:
        self.last_candle = last_candle
        self.is_ready = False

    def __repr__(self) -> str:
        return f'Last candle: {dt.datetime.strftime(self.last_candle, "%y-%m-%d %H:%M")}, is_ready: {self.is_ready}'