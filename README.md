# Portfolio Analysis CLI

A command-line interface (CLI) tool for portfolio analysis and asset management. This application allows you to:
* Download historical asset data from Yahoo Finance.
* Parse raw CSV data from Investing.com or Nasdaq.
* Compute key financial metrics for individual assets, including Sharpe ratio, Sortino ratio, beta, and Jensen's alpha.
* Optimize portfolio allocations and visualize feasible portfolios with risk-return plots.

## Environment Setup
Follow these steps to configure a Windows virtual environment and install dependencies:
```bash
# Create a virtual environment using uv
uv venv .venv --no-project --python 3.12 --python-preference only-managed

# Install required packages
uv pip install -r requirements.txt

# Activate the virtual environment
.venv\Scripts\activate

# Navigate to source code folder
cd src/
```

## Usage
To see all available commands and their descriptions:
```bash
python main.py --help
```

To get help for a specific command:
```bash
python main.py [COMMAND] --help
```

## Examples
Download historical data for all tickers defined in your configuration:
```bash
python main.py download-data --filename yf_data.csv
```

Parse raw CSV data from Investing.com:
```bash
python main.py parse-data --source inv --dir-path ../downloads/raw --filename parsed_data.csv
```

Compute annualized Sharpe ratios for assets:
```bash
python main.py asset-sharpe --file-path ../downloads/parsed_data.csv
```

Optimize a portfolio and display the optimal weights:
```bash
python main.py portfolio-opt --file-path ../downloads/parsed_data.csv
```

Generate a feasible portfolio plot:
```bash
python main.py portfolios-plot --file-path ../downloads/parsed_data.csv --portfolios 1000
```

## Notes
* All data files are stored in the `downloads` folder by default.
* Ensure that your input CSV files follow the expected schema for each source:
    * Investing.com: "Date","Price","Open","High","Low","Vol.","Change %"
    * Nasdaq: Date,Close/Last,Open,High,Low
* Plots are saved in the `temp` folder with random filenames.
