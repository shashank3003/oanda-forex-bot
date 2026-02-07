from infrastructure.instrument_collection import instrumentCollection
from simulation.ema_macd import run_ema_macd

def main():
    instrumentCollection.loadInstruments('./data')
    run_ema_macd(instrumentCollection)

if __name__ == '__main__':
    main()