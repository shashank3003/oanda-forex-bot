import pandas as pd
import datetime as dt
from dateutil import parser
from api.oanda_api import OandaApi
from infrastructure.instrument_collection import InstrumentCollection

CANDLES = 3000

# This is increments in minutes
INCREMENTS = {"M5": 5 * 3000, "H1": 60 * 3000, "H4": 240 * 3000}


def save_data(final_df: pd.DataFrame, file_path, granularity, pair):
    filename = f"{file_path}/{pair}_{granularity}.csv"

    final_df.reset_index(inplace=True)
    final_df.drop_duplicates(subset='time', inplace=True)
    final_df.sort_values(by='time', inplace=True)

    final_df.to_csv(filename, index=False)
    msg = f'*** {pair} {granularity} {final_df.time.min()} - {final_df.time.max()}'
    print(f"*** {msg} --> {final_df.shape[0]} CANDLES SAVED! ***")


def fetch_candles(
    pair, granularity, start_d: dt.datetime, end_d: dt.datetime, api: OandaApi
):
    attempts = 0

    while attempts < 3:
        candles_df = api.get_candels_df(
            pair=pair, granularity=granularity, start_date=start_d, end_date=end_d
        )

        if candles_df is not None and candles_df.empty == False:
            return candles_df

        attempts += 1
    
    return None


def collect_data(pair, granularity, start_d, end_d, file_path, api: OandaApi):
    increment = INCREMENTS[granularity]

    dfs = []

    from_date = parser.parse(start_d)
    end_date = parser.parse(end_d)

    to_date = from_date

    while from_date < end_date:
        to_date = from_date + dt.timedelta(minutes=increment)

        if to_date > end_date:
            to_date = end_date

        candles = fetch_candles(pair, granularity, from_date, to_date, api)

        if candles is not None:
            dfs.append(candles)
            print(f"{pair} {granularity} {from_date} {to_date} --> {candles.shape[0]} CANDLES")
        else:
            print(f"{pair} {granularity} {from_date} {to_date} --> NO CANDLES")

        from_date = to_date

    if len(dfs) > 0:
        final_df = pd.concat(dfs)
        save_data(final_df, file_path, granularity, pair)
    else:
        print(f"{pair} {granularity} --> NO DATA SAVED!")


def run_collection():
    api = OandaApi()
    instruments = InstrumentCollection()
    instruments.loadInstruments("./data")
    currency = ["USD", "EUR", "AUD", "JPY", "CAD", "GBP", "NZD"]

    for granularity in ["H4", "H1", "M5"]:
        for i in currency:
            for j in currency:
                pair = f"{i}_{j}"
                if pair in instruments.instruments_dict:
                    collect_data(
                        pair, granularity, "2016-01-01", "2021-12-31", "./data", api
                    )
