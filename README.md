# OANDA Forex Trading Bot

A Python-based Forex trading bot designed to interact with the OANDA V20 API (demo account). This project includes modules for automated trading, real-time price streaming, backtesting/simulation, and data exploration.

## Project Structure

- **`bot/`**: Core trading logic, including trade management, risk calculation, and technical analysis.
- **`simulation/`**: Backtesting modules to test strategies against historical data.
- **`stream_example/`**: Real-time price streaming implementation.
- **`exploration/`**: Jupyter notebooks for data fetching and initial setup.
- **`api/`**: OANDA API wrapper and helper functions.
- **`infrastructure/`**: Shared infrastructure code (e.g., instrument collection).
- **`models/`**: Data models for prices, trades, and instruments.

## Setup & and Installation

1.  **Install Dependencies**: Ensure you have Python installed. The project requires the following packages:
    *   `requests`: For making API calls.
    *   `pandas`: For data manipulation and analysis.
    *   `python-dateutil`: For parsing dates.
    *   `numpy`: For numerical operations in technical indicators.
    *   `matplotlib` & `plotly`: For plotting and visualization.
    *   `openpyxl`: For Excel file I/O.

    Install them using pip:
    ```bash
    pip install requests pandas python-dateutil numpy matplotlib plotly openpyxl
    ```
2.  **Configure API Keys**:
    *   Open `constants/defs.py`.
    *   Replace `[YOUR_API_KEY]` and `[YOUR_ACCOUNT_ID]` with your actual OANDA API key and Account ID.
    *   **Important**: Do not commit your real API keys to version control! Use environment variables or a separate configuration file if possible.

## Data Initialization

Before running the bot or simulations, you must initialize the `instruments.json` file. This file contains essential metadata (pip value, precision, etc.) for the currency pairs.

1.  Open `exploration/fetching_candles.ipynb` in Jupyter Notebook or VS Code.
2.  Run the cells to fetch the instruments list from OANDA and save it to `data/instruments.json`.
3.  (Optional) You can also use this notebook to fetch historical candle data for backtesting.

## Running the Bot

To start the automated trading bot:

```bash
python run_bot.py
```

This will:
1.  Load instrument data from `data/instruments.json`.
2.  Initialize the `Bot` class.
3.  Start processing candles and executing trades based on the logic defined in `bot/`.

## Running Simulations (Backtesting)

To test strategies against historical data:

```bash
python run_simulation.py
```

This script uses the `simulation` module (e.g., `ema_macd.py`) to run backtests. Ensure you have historical data (CSV files) in the `data/` directory, which can be fetched using the `fetching_candles.ipynb` notebook.

## Streaming Prices

To stream real-time prices from OANDA:

```bash
python run_streamer.py
```

This will connect to the OANDA pricing stream and print/process price updates in real-time.

## Notes

- The `data/` directory is ignored by Git (except for `instruments.json`) to prevent large historical datasets from being uploaded.
- strategies are defined in `bot/technicals_manager.py` and simulation files.
