class TradeDecision:
    def __init__(self, row) -> None:
        self.pair = row.PAIR
        self.gain = row.GAIN
        self.loss = row.LOSS
        self.tp = row.TP
        self.sl = row.SL
        self.signal = row.SIGNAL

    def __repr__(self) -> str:
        return f'TradeDecision(): {self.pair} signal:{self.signal} gain:{self.gain:.4f} TP:{self.tp:.4} SL:{self.sl:.4}'