import requests
import constants.defs as defs
from datetime import datetime as dt
import pandas as pd
import json
from infrastructure.instrument_collection import instrumentCollection as ic
from models.api_price import ApiPrice
from models.open_trades import OpenTrade


class OandaApi:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            (
                defs.SECURE_HEADER                
            )
        )

    def make_request(
        self, url, code=200, verb="get", params=None, body=None, headers=None
    ):
        full_url = f"{defs.OANDA_URL}/{url}"

        if body is not None:
            body = json.dumps(body)

        try:
            response = None

            if verb == "get":
                response = self.session.get(full_url, params=params, headers=headers)

            elif verb == "post":
                response = self.session.post(
                    full_url, params=params, headers=headers, data=body
                )

            elif verb == "put":
                response = self.session.put(
                    full_url, params=params, headers=headers, data=body
                )

            if response == None:
                return False, {"error": "No response"}

            if response.status_code == code:
                return True, response.json()
            else:
                return False, response.json()

        except Exception as e:
            
            print(f'Error: {e}')
            return False, {"error": e}

    def get_account_endpoint(self, endpoint, data_key):
        url = f"accounts/{defs.ACCOUNT_ID}/{endpoint}"
        status, data = self.make_request(url)

        if status and data_key in data:
            return data[data_key]
        else:
            print("Error get_account_endpoint()", data)
            return None

    def get_account_summary(self):
        return self.get_account_endpoint("summary", "account")

    def get_account_instruments(self):
        return self.get_account_endpoint("instruments", "instruments")

    def fetch_candels(
        self,
        pair,
        count=10,
        granularity="H1",
        start_date=None,
        end_date=None,
        price="MBA",
    ):
        url = f"instruments/{pair}/candles"
        params = {"granularity": granularity, "price": price}

        if start_date is not None and end_date is not None:
            date_format = "%Y-%m-%dT%H:%M:%SZ"
            params["from"] = dt.strftime(start_date, date_format)
            params["to"] = dt.strftime(end_date, date_format)
        else:
            params["count"] = count

        ok, data = self.make_request(url, params=params)

        if ok and "candles" in data:
            return data["candles"]
        else:
            print("Error fetch_candels()", params, data)
            return None

    def get_candels_df(self, pair, **kwargs):
        data = self.fetch_candels(pair, **kwargs)

        if data is None:
            return None

        if len(data) == 0:
            return pd.DataFrame()

        candels_data = []
        prices = ["bid", "mid", "ask"]
        ohlc = ["o", "h", "l", "c"]

        for candle in data:
            if not candle["complete"]:
                continue

            data = {"time": candle["time"], "volume": candle["volume"]}

            for p in prices:
                if p in candle:
                    for o in ohlc:
                        data[p + "_" + o] = float(candle[p][o])

            candels_data.append(data)

        df = pd.DataFrame(candels_data)
        df.set_index("time", inplace=True)
        df.index = pd.to_datetime(df.index)

        return df

    def get_last_completed_candle(self, pair, granularity):
        candles = self.get_candels_df(pair, granularity=granularity, count=10)

        if candles.shape[0] == 0:
            return None

        return candles.iloc[-1].name

    def place_trade(
        self,
        pair: str,
        units: float,
        direction=1,
        take_profit: float = None,
        stop_loss: float = None,
    ):
        URL = f"accounts/{defs.ACCOUNT_ID}/orders"
        instrument = ic.instruments_dict[pair]

        units = round(units, instrument.tradeUnitsPrecision) * direction

        body = {
            "order": {
                "units": str(units),
                "instrument": pair,
                "type": "MARKET",
            }
        }

        if take_profit is not None:
            tpd = dict(price=str(round(take_profit, instrument.displayPrecision)))
            body["order"]["takeProfitOnFill"] = tpd

        if stop_loss is not None:
            std = dict(price=str(round(stop_loss, instrument.displayPrecision)))
            body["order"]["stopLossOnFill"] = std

        # print(body)

        ok, data = self.make_request(URL, verb="post", body=body, code=201)
        # print(ok, data)

        if ok and "orderFillTransaction" in data:
            return data["orderFillTransaction"]["id"]

        return None

    def close_trade(self, trade_id: str):
        URL = f"accounts/{defs.ACCOUNT_ID}/trades/{trade_id}/close"
        ok, _ = self.make_request(URL, verb="put", code=200)

        if ok:
            print("Trade closed: ", trade_id)
        else:
            print("Error close_trade()", trade_id)

        return ok

    def get_open_trade(self, trade_id):
        URL = f"accounts/{defs.ACCOUNT_ID}/trades/{trade_id}"
        ok, data = self.make_request(URL)

        if ok and "trade" in data:
            return OpenTrade(data["trade"])

    def get_open_trades(self):
        URL = f"accounts/{defs.ACCOUNT_ID}/trades"
        ok, data = self.make_request(URL)

        if ok and "trades" in data:
            return [OpenTrade(trade) for trade in data["trades"]]

    def get_prices(self, instument_list):
        URL = f"accounts/{defs.ACCOUNT_ID}/pricing"
        params = dict(
            instruments=",".join(instument_list),
            includeHomeConversions = True
        )

        ok, data = self.make_request(URL, params=params)

        if ok and "prices" in data and 'homeConversions' in data:
            return [ApiPrice(x, data['homeConversions']) for x in data["prices"]]

        return None
