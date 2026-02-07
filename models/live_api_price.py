from models.base_api_price import BaseApiPrice
from dateutil import parser

class LiveApiPrice(BaseApiPrice):
    def __init__(self, price) -> None:
        super().__init__(price)
        self.time = parser.parse(price['time'])

    def __repr__(self) -> str:
        return f'LiveApiPrice(): {self.time} {self.instrument} {self.bid} {self.ask}'
    
    def get_dict(self):
        return {
            'time': self.time,
            'instrument': self.instrument,
            'bid': self.bid,
            'ask': self.ask
        }