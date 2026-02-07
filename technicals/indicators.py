import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go


def BollingerBands(df: pd.DataFrame, n=20, s=2):
    typical_price = (df.mid_h + df.mid_l + df.mid_c) / 3
    std = typical_price.rolling(n).std()

    df['BB_MA'] = typical_price.rolling(n).mean()
    df['BB_UB'] = df['BB_MA'] + (s * std)
    df['BB_LB'] = df['BB_MA'] - (s * std)

    return df

def ATR(df: pd.DataFrame, n=14):
    prev_close = df.mid_c.shift(1)

    tr1 = df.mid_h - df.mid_l
    tr2 = abs(df.mid_h - prev_close)
    tr3 = abs(df.mid_l - prev_close)

    tr = pd.DataFrame({ 'tr1': tr1, 'tr2': tr2, 'tr3': tr3 }).max(axis=1)

    df['ATR'] = tr.rolling(n).mean()

    return df

def KeltnerChannels(df: pd.DataFrame, n_kt=20, n_atr=10):
    df['EMA'] = df.mid_c.ewm(span=n_kt, min_periods=n_kt).mean()

    df = ATR(df, n_atr)
    df['KC_H'] = df.EMA + (2 * df.ATR)
    df['KC_L'] = df.EMA - (2 * df.ATR)

    df.drop(columns=['ATR'], inplace=True)

    return df

def RSI(df: pd.DataFrame, n=14):
    alpha = 1.0 / n

    price_diff = df.mid_c.diff()
    gain = pd.Series([x if x >= 0 else 0.0 for x in price_diff], name='gain', index=df.index)
    loss = pd.Series([x * -1 if x < 0 else 0.0 for x in price_diff], name='loss', index=df.index)

    gain_avg = gain.ewm(min_periods=n, alpha=alpha).mean()
    loss_avg = loss.ewm(min_periods=n, alpha=alpha).mean()

    rs = gain_avg / loss_avg
    df[f'RSI_{n}'] = 100 - (100 / (1 + rs))

    return df

def MACD(df: pd.DataFrame, n_fast=12, n_slow=26, n_signal=9):
    ema_short = df.mid_c.ewm(span=n_fast, min_periods=n_fast).mean()
    ema_long = df.mid_c.ewm(span=n_slow, min_periods=n_slow).mean()
    
    df['MACD'] = ema_short - ema_long
    df['Signal'] = df.MACD.ewm(span=n_signal, min_periods=n_signal).mean()

    df['HIST'] = df.MACD - df.Signal

    return df