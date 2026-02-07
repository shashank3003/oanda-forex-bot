class BaseApiPrice:
    def __init__(self, price) -> None:
        self.instrument = price['instrument']
        self.bid = float(price['bids'][0]['price'])
        self.ask = float(price['asks'][0]['price'])

