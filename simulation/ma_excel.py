import pandas as pd

WIDTHS = {
        'L:L': 20,
        'B:J': 12
    }

def set_col_width(pair, writer):
    worksheet = writer.sheets[pair]
    for cols, width in WIDTHS.items():
        worksheet.set_column(cols, width)

def get_line_chart(book, sheetname, label_col, data_col, start_row, end_row, title):
    chart = book.add_chart({"type": "line"})

    chart.add_series(
        {
            "categories": [
                sheetname,
                start_row,
                label_col,
                end_row,
                label_col,
            ],
            "values": [sheetname, start_row, data_col, end_row, data_col],
            "line": {"color": "blue"},
        }
    )

    chart.set_title({"name": title})
    chart.set_legend({"none": True})
    return chart


def add_line_charts(pair, cross, df, writer):
    workbook = writer.book
    worksheet = writer.sheets[pair]

    chart = get_line_chart(
        workbook, pair, 11, 12, 1, df.shape[0], f"GAIN_C {pair} {cross}"
    )
    chart.set_size({"x_scale": 2.5, "y_scale": 2.5})
    worksheet.insert_chart("O1", chart)


def add_pair_charts(df_ma_results: pd.DataFrame, df_ma_trades: pd.DataFrame, writer):
    cols = ["time", "gains_c"]
    df_temp = df_ma_results.drop_duplicates(subset=["pair"])

    for _, row in df_temp.iterrows():
        dft = df_ma_trades[
            (df_ma_trades.pair == row.pair) & (df_ma_trades.cross == row.cross)
        ]

        dft[cols].to_excel(
            writer,
            sheet_name=row.pair,
            index=False,
            startrow=0,
            startcol=11,
        )
        set_col_width(row.pair, writer)
        add_line_charts(row.pair, row.cross, dft, writer)


def add_to_excel_sheet(df_ma_results, writer):
    for pair in df_ma_results["pair"].unique():
        df_ma_results_pair = df_ma_results[df_ma_results["pair"] == pair]
        df_ma_results_pair.to_excel(writer, sheet_name=pair, index=False)


def prepare_data(df_ma_results, df_ma_trades):
    df_ma_results.sort_values(
        by=["pair", "gain"], ascending=[True, False], inplace=True
    )

    df_ma_trades["time"] = [t.replace(tzinfo=None) for t in df_ma_trades["time"]]


def process_data(df_ma_results, df_ma_trades, writer):
    prepare_data(df_ma_results, df_ma_trades)
    add_to_excel_sheet(df_ma_results, writer)
    add_pair_charts(df_ma_results, df_ma_trades, writer)


def create_excel(df_ma_results, df_ma_trades, granularity):
    filename = f"ma_sim_{granularity}.xlsx"
    writer = pd.ExcelWriter(filename, engine="xlsxwriter")

    process_data(
        df_ma_results[df_ma_results.granularity == granularity].copy(),
        df_ma_trades[df_ma_trades.granularity == granularity].copy(),
        writer,
    )

    writer.close()

def create_ma_cross_result(granularity):
    df_ma_results = pd.read_csv("./data/SMA_Results.csv")
    df_ma_trades = pd.read_csv("./data/SMA_Trades.csv", parse_dates=["time"])

    create_excel(df_ma_results, df_ma_trades, granularity)

if __name__ == "__main__":
    df_ma_results = pd.read_csv("../data/SMA_Results.csv")
    df_ma_trades = pd.read_csv("../data/SMA_Trades.csv", parse_dates=["time"])

    create_excel(df_ma_results, df_ma_trades, "H4")
