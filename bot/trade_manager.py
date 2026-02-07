from api.oanda_api import OandaApi
from bot.trade_risk_calculator import get_trade_units
from models.TradeDecision import TradeDecision


def get_open_trade(pair, api: OandaApi):
    opne_trade = api.get_open_trades()

    for ot in opne_trade:
        if ot.instrument == pair:
            return ot

    return None


def place_trade(trade_decision: TradeDecision, api: OandaApi, log_msg, log_error, trade_risk):
    ot = get_open_trade(trade_decision.pair, api)

    if ot is not None:
        log_msg(
            f"Failed to open trade {trade_decision}, Trade for {trade_decision.pair} already open",
            trade_decision.pair,
        )
        return None

    trade_units = get_trade_units(api, trade_decision.pair, trade_decision.signal, trade_decision.loss, trade_risk, log_msg)

    trade_id = api.place_trade(
        trade_decision.pair,
        trade_units,
        trade_decision.signal,
        trade_decision.tp,
        trade_decision.sl,
    )

    if trade_id is None:
        log_error(f'ERROR placing trade: {trade_decision}')
        log_msg(f'ERROR placing trade: {trade_decision}', trade_decision.pair)
    else:
        log_msg(f'Placed trade_id:{trade_id} for {trade_decision}', trade_decision.pair)
