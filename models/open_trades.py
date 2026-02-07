
class OpenTrade:

    def __init__(self, trade) -> None:
        self.id = trade['id']
        self.instrument = trade['instrument']
        self.price = float(trade['price'])
        self.currentUnits = float(trade['currentUnits'])
        self.unrealizedPL = float(trade['unrealizedPL'])
        self.marginUsed = float(trade['marginUsed'])

    def __repr__(self) -> str:
        return str(vars(self))