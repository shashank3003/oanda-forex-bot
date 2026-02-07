class Instrument:
    def __init__(
        self, name, inst_type, displayName, pipLocation, tradeUnitsPrecision, marginRate, displayPrecision
    ):
        self.name = name
        self.inst_type = inst_type
        self.displayName = displayName
        self.pipLocation = pow(10, pipLocation)
        self.tradeUnitsPrecision = tradeUnitsPrecision
        self.marginRate = float(marginRate)
        self.displayPrecision = int(displayPrecision)

    def __repr__(self) -> str:
        return str(vars(self))

    @classmethod
    def FromApiObj(cls, obj) -> "Instrument":
        return Instrument(
            obj["name"],
            obj["type"],
            obj["displayName"],
            obj["pipLocation"],
            obj["tradeUnitsPrecision"],
            obj["marginRate"],
            obj['displayPrecision']
        )
