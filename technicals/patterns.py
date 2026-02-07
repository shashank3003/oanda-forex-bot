import pandas as pd

HANGING_MAN_HEIGHT = 75.0
HANGING_MAN_BODY = 15.0
SHOOTING_STAR_BODY = 25.0
SPINNING_TOP_LOW = 40.0
SPINNING_TOP_HIGH = 60.0
ENGULFING_FACTOR = 1.1

TWEEZER_BODY = 15.0
TWEEZER_HL_CHANGE = .01
TWEEZER_TOP_BODY = 40.0
TWEEZER_BOTTOM_BODY = 60.0

MORNING_STAR_PREV2_BODY = 90.0
MORNING_STAR_PREV_BODY = 10.0


def _get_candle_stats(df: pd.DataFrame):
    df_can = df.copy()
    direction = df_can.mid_c - df_can.mid_o
    body_size = abs(direction)
    # 1 for green candle, -1 for red
    candle_type = [1 if x>=0 else -1 for x in direction]

    candle_full_range = df_can.mid_h - df_can.mid_l
    body_ptc = body_size / candle_full_range * 100
    body_upper = df_can[['mid_o', 'mid_c']].max(axis=1)
    body_lower = df_can[['mid_o', 'mid_c']].min(axis=1)
    body_top_ptc = (body_upper - df_can.mid_l) / candle_full_range * 100
    body_bottom_ptc = (body_lower  - df_can.mid_l) / candle_full_range * 100

    body_size_change = body_size.pct_change() * 100
    low_change = df_can.mid_l.pct_change() * 100
    high_change = df_can.mid_h.pct_change() * 100
    mid_price = candle_full_range / 2 + df_can.mid_l

    df_can['upper'] = body_upper
    df_can['lower'] = body_lower
    df_can['body_top_ptc'] = body_top_ptc
    df_can['body_bottom_ptc'] = body_bottom_ptc
    df_can['body_ptc'] = body_ptc
    df_can['candle_type'] = candle_type
    df_can['body_size'] = body_size
    df_can['body_size_change'] = body_size_change
    df_can['low_change'] = low_change
    df_can['high_change'] = high_change
    df_can['mid_price'] = mid_price
    df_can['body_prev'] = df_can.body_size.shift(1)
    df_can['candle_type_prev'] = df_can.candle_type.shift(1)
    df_can['candle_type_prev2'] = df_can.candle_type.shift(2)
    df_can['body_ptc_prev'] = df_can['body_ptc'].shift(1)
    df_can['body_ptc_prev2'] = df_can['body_ptc'].shift(2)
    df_can['mid_price_prev2'] = df_can.mid_price.shift(2)

    return df_can


def apply_hanging_man(row):
    if row['body_bottom_ptc'] > HANGING_MAN_HEIGHT and row['body_ptc'] < HANGING_MAN_BODY:
        return True
    
    return False

def apply_shooting_star(row):
    if row['body_top_ptc'] < SHOOTING_STAR_BODY and row['body_ptc'] < HANGING_MAN_BODY:
        return True
    
    return False

def apply_spinning_top(row):
    if row['body_top_ptc'] < SPINNING_TOP_HIGH and row['body_bottom_ptc'] > SPINNING_TOP_LOW and row['body_ptc'] < HANGING_MAN_BODY:
        return True
    
    return False

def apply_engulfing(row):
    if row['candle_type_prev'] != row['candle_type'] and row['body_size'] > (row['body_prev'] * ENGULFING_FACTOR):
        return True
    
    return False

def apply_tweezer_top(row):
    if abs(row.body_size_change) < TWEEZER_BODY:
        if row.candle_type == -1 and row.candle_type != row.candle_type_prev:
            if row.high_change < TWEEZER_HL_CHANGE and row.low_change < TWEEZER_HL_CHANGE:
                if row.body_top_ptc < TWEEZER_TOP_BODY:
                    return True
            
    return False

def apply_tweezer_bottom(row):
    if abs(row.body_size_change) < TWEEZER_BODY:
        if row.candle_type == 1 and row.candle_type != row.candle_type_prev:
            if row.high_change < TWEEZER_HL_CHANGE and row.low_change < TWEEZER_HL_CHANGE:
                if row.body_bottom_ptc > TWEEZER_BOTTOM_BODY:
                    return True
            
    return False

def apply_morning_star(row, direction=1):
    if row.body_ptc_prev2 > MORNING_STAR_PREV2_BODY and row.body_ptc_prev < MORNING_STAR_PREV_BODY:
        if row.candle_type == direction and row.candle_type_prev2 != row.candle_type:
            if direction == 1:
                if row.mid_c > row.mid_price_prev2:
                    return True
            else:
                if row.mid_c < row.mid_price_prev2:
                    return True
                
    return False

def _set_pattens(df_can: pd.DataFrame):
    df_can['HANGING_MAN'] = df_can.apply(apply_hanging_man, axis=1)
    df_can['SHOOTING_STAR'] = df_can.apply(apply_shooting_star, axis=1)
    df_can['SPINNING_TOP'] = df_can.apply(apply_spinning_top, axis=1)
    df_can['ENGULFING'] = df_can.apply(apply_engulfing, axis=1)

    df_can['TWEEZER_TOP'] = df_can.apply(apply_tweezer_top, axis=1)
    df_can['TWEEZER_BOTTOM'] = df_can.apply(apply_tweezer_bottom, axis=1)
    df_can['MORNING_STAR'] = df_can.apply(apply_morning_star, axis=1)
    df_can['EVENING_STAR'] = df_can.apply(apply_morning_star, axis=1, direction=-1)


def get_pattern(df: pd.DataFrame):
    df_can = _get_candle_stats(df)
    _set_pattens(df_can)
    return df_can

def apply_patterns(df: pd.DataFrame):
    df_can = _get_candle_stats(df)
    _set_pattens(df_can)
    return df_can