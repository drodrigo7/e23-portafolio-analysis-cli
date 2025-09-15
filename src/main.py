# main.py
# ==================================================
# requirements
from typer import Typer, Option, BadParameter
# defined
from constants.constants import var
from service.service import Analysis, DataSource
# --------------------------------------------------

app = Typer(help=' '.join([15*'==', '📊 Portfolio Analysis CLI', 15*'==']),)

@app.command(hidden=True)
def __hidden():
    ...

@app.command(hidden=False)
def download_data(
    filename: str = Option(
        default='yf_data.csv',
        help='Output filename for the downloaded Yahoo Finance data (saved in the "downloads" folder).'
    )
) -> None:
    '''
    Download historical price data from Yahoo Finance.
    
    The assets to download are defined in the ``YF_TICKERS`` variable
    inside the ``variables.yaml`` configuration file. By default, the 
    data is saved to the ``downloads`` folder as ``yf_data.csv``, unless 
    a different filename is specified.
    '''
    _ = DataSource.yf_download_historical(filename, var.YF_TICKERS, var.YF_START_DATE, var.YF_END_DATE)
    return None

def _parse_data_cb(source: str) -> str:
    if source not in ['inv', 'nas']:
        raise BadParameter('Allowed values: "inv" or "nas"')
    return source

@app.command(hidden=False)
def parse_data(
    source: str = Option(
        ...,
        callback=_parse_data_cb,
        help='Data source to parse: "inv" (Investing.com) or "nas" (Nasdaq).'
    ),
    dir_path: str = Option(
        ...,
        help='Directory containing the raw CSV files downloaded from the selected source.'
    ),
    filename: str = Option(
        default='parsed_data.csv',
        help='Output filename for the consolidated dataset (saved in the "downloads" folder).'
    )
) -> None:
    '''
    Parse and consolidate raw asset data into a single CSV file.
    
    This command reads multiple individual CSV files downloaded from 
    **Investing.com** or **Nasdaq**, parses their contents, and merges 
    them into a single dataset. The result is saved in the ``downloads`` 
    folder with the specified filename (default: ``parsed_data.csv``).
    
    As of September 15, 2024, the expected input schemas are:
    
    - **Investing.com CSV schema**  
      ``"Date","Price","Open","High","Low","Vol.","Change %"``
    
    - **Nasdaq CSV schema**  
      ``Date,Close/Last,Open,High,Low``
    
    The resulting consolidated CSV has the following schema:
    
    - **Output schema**  
      ``Date,[Asset_Ticker],[Asset_Ticker],[Asset_Ticker],...``
    '''
    match source:
        case 'inv':
            _ = DataSource.parse_investing_csv(filename, dir_path)
            return None
        case 'nas':
            _ = DataSource.parse_nasdaq_csv(filename, dir_path)
            return None
        case _:
            raise BadParameter('Parameter error.')

@app.command(hidden=False)
def asset_sharpe(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily asset price data.'
    )
) -> None:
    '''
    Compute and display the annualized Sharpe ratio for individual assets.
    
    This command calculates the annualized Sharpe ratio for each asset 
    in the provided dataset. The Sharpe ratio measures risk-adjusted 
    performance by comparing excess return to volatility. Results are 
    printed to the console.
    '''
    _ = Analysis.annualized_sharpe_ratio(file_path)
    return None

@app.command(hidden=False)
def asset_sortino(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily asset price data.'
    )
) -> None:
    '''
    Compute and display the annualized Sortino ratio for individual assets.
    
    This command calculates the annualized Sortino ratio for each asset 
    in the provided dataset. The Sortino ratio is a risk-adjusted 
    performance metric similar to the Sharpe ratio, but it penalizes only 
    downside volatility. Results are printed to the console.
    '''
    _ = Analysis.annualized_sortino_ratio(file_path)
    return None

@app.command(hidden=False)
def asset_beta(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily price data for the assets.'
    ),
    benchmark_asset: str = Option(
        ...,
        help='Column name of the benchmark asset representing the market portfolio.'
    )
) -> None:
    '''
    Compute and display the beta of selected assets relative to a benchmark.
    
    This command calculates the beta for each asset in the dataset relative 
    to a specified benchmark asset. Beta measures the sensitivity of an 
    asset's returns to movements in the benchmark (market) returns. 
    Results are printed to the console.
    '''
    _ = Analysis.estimate_assets_beta(file_path, benchmark_asset)
    return None

@app.command(hidden=False)
def asset_jensen(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily price data for the assets.'
    ),
    benchmark_asset: str = Option(
        ...,
        help='Column name of the benchmark asset representing the market portfolio.'
    )
) -> None:
    '''
    Compute and display the Jensen's alpha of selected assets relative to a benchmark.
    
    This command calculates Jensen's alpha for each asset in the dataset. 
    Jensen's alpha measures the asset's performance relative to the 
    expected return predicted by the Capital Asset Pricing Model (CAPM) 
    given its beta relative to the benchmark. Positive alpha indicates 
    outperformance, while negative alpha indicates underperformance. 
    Results are printed to the console.
    '''
    _ = Analysis.estimate_jensen_alpha(file_path, benchmark_asset)
    return None

@app.command()
def portfolio_opt(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily price data for the assets.'
    )
) -> None:
    '''
    Compute and display the optimal portfolio weights for selected assets.
    
    This command calculates the optimal allocation of assets in a portfolio 
    based on their historical price data. The optimization aim to maximize 
    risk-adjusted returns (Sharpe ratio). The resulting asset weights, 
    portfolio mean return and volatility are printed to the console.
    '''
    _ = Analysis.optimize_portfolio(file_path)
    return None

@app.command(hidden=False)
def portfolios_plot(
    file_path: str = Option(
        ...,
        help='Path to the file containing daily price data for the assets.'
    ),
    portfolios: int = Option(
        default=1000,
        help='Number of portfolios to simulate for the feasible portfolio plot.'
    )
) -> None:
    '''
    Generate and save a plot of feasible portfolios composed of selected assets.
    
    This command simulates a number of random portfolios based on the
    historical asset price data and visualizes them in a risk-return
    space (feasible portfolios). The resulting plot is saved in the
    ``temp`` folder with a randomly generated filename.
    '''
    _ = Analysis.plot_feasible_portfolios(file_path, portfolios)
    return None

if __name__ == '__main__':
    app()
