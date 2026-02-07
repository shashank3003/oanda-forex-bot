from api.oanda_api import OandaApi
from constants.defs import SELL
from infrastructure.instrument_collection import instrumentCollection as ic

def get_trade_units(api: OandaApi, pair, signal, loss, trade_risk, log_msg):
    prices = api.get_prices([pair])

    if prices is None or len(prices) == 0:
        log_msg(f'get_trade_units() Prices is none', pair)
        return False
    
    price = None
    for p in prices:
        if p.instrument == pair:
            price = p

    if price is None:
        log_msg(f'get_trade_units() Price is none???', pair)
        return False

    log_msg(f'get_trade_units() {price}', pair)

    conv = price.buy_conversion
    if signal == SELL:
        conv = price.sell_conversion

    pipLocation = ic.instruments_dict[pair].pipLocation
    num_pips = loss / pipLocation
    per_pip_loss = trade_risk / num_pips
    units = per_pip_loss / ( conv * pipLocation)

    log_msg(f'get_trade_units() {pipLocation} {num_pips} {per_pip_loss} {units:.1f}', pair)
    return units