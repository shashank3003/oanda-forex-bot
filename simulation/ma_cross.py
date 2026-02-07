import pandas as pd
from infrastructure.instrument_collection import instrumentCollection as ic
import os.path

BUY = 1
SELL = -1
NONE = 0
get_ma_col = lambda x: f"ma_{x}"
get_cross = lambda x: f"{x.ma_s}_{x.ma_l}"


class SMAResult:
    def __init__(self, trades_df, pair_name, ma_s, ma_l, granularity):
        self.trades_df = trades_df
        self.pair_name = pair_name
        self.ma_s = ma_s
        self.ma_l = ma_l
        self.granularity = granularity
        self.results = self.calculate_results()

    def __repr__(self) -> str:
        return str(self.results)

    def calculate_results(self):
        return dict(
            pair=self.pair_name,
            num_trades=self.trades_df.shape[0],
            gain=int(self.trades_df["gains"].sum()),
            mean_gain=int(self.trades_df["gains"].mean()),
            min_gain=int(self.trades_df["gains"].min()),
            max_gain=int(self.trades_df["gains"].max()),
            cross=f"{self.ma_s}_{self.ma_l}",
            ma_s=self.ma_s,
            ma_l=self.ma_l,
            granularity=self.granularity,
        )


def load_price_data(pair, granularity, ma_list):
    df = pd.read_csv(
        f"./data/{pair}_{granularity}.csv", index_col=0, parse_dates=["time"]
    )
    df['time'] = df.index

    for i in ma_list:
        df[get_ma_col(i)] = df["mid_c"].rolling(i).mean()

    df.dropna(inplace=True)
    return df


def get_trades_df(df, instrument, granularity):
    price_data = df[df.trades != NONE].copy()
    price_data["diff"] = price_data.mid_c.diff().shift(-1)
    price_data.fillna(0, inplace=True)
    price_data["granularity"] = granularity
    price_data["pair"] = instrument.name

    price_data["gains"] = price_data["diff"] / instrument.pipLocation
    price_data["gains"] = price_data.gains * price_data.trades
    price_data["gains_c"] = price_data["gains"].cumsum()
    return price_data


def is_trade(row):
    if row["delta"] >= 0 and row["delta_prev"] < 0:
        return BUY
    elif row["delta"] < 0 and row["delta_prev"] >= 0:
        return SELL

    return NONE


def append_df_to_file(df, filepath):
    if os.path.isfile(filepath):
        file_df = pd.read_csv(filepath)
        df = pd.concat([file_df, df])

    df.to_csv(filepath, index=False)
    print(f"Saved to {filepath}", df.shape)

def get_filepath(path, filename):
    return f"{path}/{filename}.csv"


def process_macro(results_list, filepath):
    results = [r.results for r in results_list]
    df = pd.DataFrame(results)
    append_df_to_file(df, filepath)


def process_trades(results_list, filepath):
    results = [r.trades_df for r in results_list]
    df = pd.concat(results)
    append_df_to_file(df, filepath)


def process_result(results_list, path):
    process_macro(results_list, get_filepath(path, "SMA_Results"))
    process_trades(results_list, get_filepath(path, "SMA_Trades"))


def access_result(df, instrument, ma_s, ma_l, granularity):
    df_analysis = df.copy()
    df_analysis["delta"] = df_analysis[get_ma_col(ma_s)] - df_analysis[get_ma_col(ma_l)]
    df_analysis["delta_prev"] = df_analysis["delta"].shift(1)
    df_analysis["trades"] = df_analysis.apply(is_trade, axis=1)

    trades_df = get_trades_df(df_analysis, instrument, granularity)
    trades_df['ma_s'] = ma_s
    trades_df['ma_l'] = ma_l
    trades_df["cross"] = trades_df.apply(get_cross, axis=1)
    
    return SMAResult(trades_df, instrument.name, ma_s, ma_l, granularity)


def analyse_inst(instrument, granularity, ma_short, ma_long, path):
    ma_list = set(ma_short + ma_long)
    pair = instrument.name
    results_list = []

    try:
        df = load_price_data(pair, granularity, ma_list)

        for ma_l in ma_long:
            for ma_s in ma_short:
                if ma_l <= ma_s:
                    continue

                result = access_result(df, instrument, ma_s, ma_l, granularity)
                results_list.append(result)
        process_result(results_list, path)
    except:
        pass



def run_ma_sim(
    instruments=["EUR", "CAD", "AUD", "JPY"],
    granularity=["H1"],
    ma_short=[10],
    ma_long=[20, 40],
    path='./data'
):
    ic.loadInstruments("./data")
    for g in granularity:
        for i in instruments:
            for j in instruments:
                pair = f"{i}_{j}"
                if pair in ic.instruments_dict.keys():
                    analyse_inst(ic.instruments_dict[pair], g, ma_short, ma_long, path)
