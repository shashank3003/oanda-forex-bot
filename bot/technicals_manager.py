import pandas as pd
from api.oanda_api import OandaApi
from models.TradeDecision import TradeDecision
from models.trade_settings import TradeSettings
from constants.defs import BUY, SELL, NONE
from technicals.indicators import BollingerBands

pd.set_option('display.max_columns', None)
pd.set_option('expand_frame_repr', False)

ADDROWS = 20

def apply_signal(row, trade_settings: TradeSettings):
    if row.SPREAD <= trade_settings.maxspread and row.GAIN >= trade_settings.mingain:
        if row.mid_c > row.BB_UB and row.mid_o < row.BB_UB:
            return SELL
        
        if row.mid_c < row.BB_LB and row.mid_o > row.BB_LB:
            return BUY
    
    return NONE

def apply_SL(row, trade_settings: TradeSettings):
    if row.SIGNAL == BUY:
        return row.mid_c - (row.GAIN / trade_settings.riskreward)
    
    if row.SIGNAL == SELL:
        return row.mid_c + (row.GAIN / trade_settings.riskreward)
    
    return 0.0

def apply_TP(row):
    if row.SIGNAL == BUY:
        return row.mid_c + row.GAIN
    
    if row.SIGNAL == SELL:
        return row.mid_c - row.GAIN
    
    return 0.0

def process_candles(df: pd.DataFrame, trade_settings: TradeSettings, log_msg):
    df['PAIR'] = trade_settings.pair
    df['SPREAD'] = df.ask_c - df.bid_c

    df = BollingerBands(df, trade_settings.n_ma, trade_settings.n_std)
    
    df['GAIN'] = abs(df.mid_c - df.BB_MA) 
    df['SIGNAL'] = df.apply(apply_signal, axis=1, trade_settings=trade_settings)

    df['TP'] = df.apply(apply_TP, axis=1)
    df['SL'] = df.apply(apply_SL, axis=1, trade_settings=trade_settings)
    df['LOSS'] = abs(df.mid_c - df.SL)

    req_cols = ['PAIR', 'mid_c', 'mid_o', 'SPREAD', 'GAIN', 'SIGNAL', 'LOSS', 'TP', 'SL']
    log_msg(f'Process candles:\n {df[req_cols].tail()}', trade_settings.pair)
    
    return df[req_cols].iloc[-1]

def fetch_candles(pair, candle_time, row_count, granularity, api: OandaApi, log_msg):
    df = api.get_candels_df(pair, granularity=granularity, count=row_count)

    if df is None or df.shape[0] == 0:
        log_msg(f'technicals_manager fetch_candles failed', pair)
        return None
    
    if df.iloc[-1].name != candle_time:
        log_msg(f'technicals_manager fetch_candles {df.iloc[-1].name} is not correct', pair)
        return None
    
    return df


def get_trade_decision(candle_time, pair, granularity, api: OandaApi, trade_settings: TradeSettings, log_msg):
    max_rows = trade_settings.n_ma + ADDROWS

    log_msg(f'tech_manager: max_rows: {max_rows} candle_time: {candle_time} granularity: {granularity}', pair)
    
    df = fetch_candles(pair, candle_time, max_rows, granularity, api, log_msg)

    if df is not None:
        last_row = process_candles(df, trade_settings, log_msg)
        if last_row.SIGNAL != NONE:
            return TradeDecision(last_row)

    return None