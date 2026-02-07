class TradeSettings:

    def __init__(self, obj, pair):
        self.pair = pair
        self.n_ma = obj["n_ma"]
        self.n_std = obj["n_std"]
        self.maxspread = obj["maxspread"]
        self.mingain = obj["mingain"]
        self.riskreward = obj["riskreward"]

    def __repr__(self) -> str:
        return str(vars(self))
    
    @classmethod
    def settings_to_str(cls, settings):
        rep_str = 'Trade settings:\n'
        for _, v in settings.items():
            rep_str += f'{v}\n'
        
        return rep_str