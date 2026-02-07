'''
class ApiPrice:

    def __init__(self, price) -> None:
        self.instrument = price['instrument']
        self.bid = float(price['bids'][0]['price'])
        self.ask = float(price['asks'][0]['price'])

        self.buy_conversion = float(price['quoteHomeConversionFactors']['positiveUnits'])
        self.sell_conversion = float(price['quoteHomeConversionFactors']['negativeUnits'])

    def __repr__(self) -> str:
        return f'ApiPrice(): {self.instrument} {self.bid} {self.ask} {self.buy_conversion:.6} {self.sell_conversion:.6}'
        
'''


from models.base_api_price import BaseApiPrice


class ApiPrice(BaseApiPrice):

    def __init__(self, price, conversionFactor) -> None:
        super().__init__(price)

        base_inst = self.instrument.split('_')[1]
        for cf in conversionFactor:
            if cf['currency'] == base_inst:
                self.buy_conversion = float(cf['positionValue'])
                self.sell_conversion = float(cf['positionValue'])

    def __repr__(self) -> str:
        return f'ApiPrice(): {self.instrument} {self.bid} {self.ask} {self.buy_conversion:.6} {self.sell_conversion:.6}'
        