import pandas as pd
import plotly.graph_objects as go
import datetime as dt
from plotly.subplots import make_subplots

class CandlePlot:
    def __init__(self, df, plotCandles = True):
        self.df = df.copy()
        self.plotCandles = plotCandles
        self._create_candles_fig()
        

    def _add_timestr(self):
        self.df["sTime"] = [
            dt.datetime.strftime(x, "s%y-%m-%d %H:%M") for x in self.df.index
        ]

    def _add_signals(self):
        # Calculate upper and lower envelopes similar to the Pine Script
        upper = self.df['upper']
        lower = self.df['lower']

        # Initialize lists to store buy and sell signals
        buy_signals = []
        sell_signals = []

        # Loop through the data to identify buy and sell signals
        for i in range(1, len(self.df)):
            if self.df['mid_c'][i] > lower[i] and self.df['mid_c'][i - 1] <= lower[i - 1]:
                buy_signals.append(i)
            elif self.df['mid_c'][i] < upper[i] and self.df['mid_c'][i - 1] >= upper[i - 1]:
                sell_signals.append(i)

        # Plot buy signals as "BUY" text below candles
        for buy_index in buy_signals:
            self.fig.add_trace(
                go.Scatter(
                    x=[self.df['sTime'][buy_index]],
                    y=[self.df['mid_c'][buy_index]],
                    mode='text',
                    text='BUY',
                    textposition='bottom center',
                    textfont=dict(size=10, color='green'),
                    showlegend=False,
                )
            )

        # Plot sell signals as "SELL" text above candles
        for sell_index in sell_signals:
            self.fig.add_trace(
                go.Scatter(
                    x=[self.df['sTime'][sell_index]],
                    y=[self.df['mid_c'][sell_index]],
                    mode='text',
                    text='SELL',
                    textposition='top center',
                    textfont=dict(size=10, color='red'),
                    showlegend=False,
                )
            )

    def _create_candles_fig(self):
        self._add_timestr()
        self.fig = make_subplots(specs=[[{"secondary_y": True}]])

        if self.plotCandles:
            self.fig.add_trace(
                go.Candlestick(
                    x=self.df.sTime,
                    open=self.df.mid_o,
                    high=self.df.mid_h,
                    low=self.df.mid_l,
                    close=self.df.mid_c,
                    line=dict(width=1),
                    opacity=1,
                    increasing=dict(fillcolor="#11cc46", line=dict(color="#2ac957")),
                    decreasing=dict(fillcolor="#ff4d4d", line=dict(color="#ed4747")),
                )
            )

    def _update_layout(self, width, height, nticks):
        self.fig.update_yaxes(gridcolor="#453e3e")

        self.fig.update_xaxes(
            gridcolor="#453e3e", rangeslider_visible=False, nticks=nticks
        )

        self.fig.update_layout(
            width=width,
            height=height,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(42, 33, 33, 1)",
            plot_bgcolor="rgba(42, 33, 33, 1)",
            font=dict(size=10, color="#fedada"),
        )

    def _add_traces(self, traces, secondary_y = False):
        for t in traces:
            self.fig.add_trace(
                go.Scatter(
                    x=self.df.sTime,
                    y=self.df[t],
                    line=dict(width=2),
                    line_shape="spline",
                    name=t
                ),
                secondary_y=secondary_y
            )

    def plot_candles(self, width=1100, height=600, nticks=5, line_traces=[], secondary_traces = [], signals=False):
        self._add_traces(line_traces)
        self._add_traces(secondary_traces, secondary_y=True)

        if signals:
            self._add_signals()

        self._update_layout(width, height, nticks)
        self.fig.show()
