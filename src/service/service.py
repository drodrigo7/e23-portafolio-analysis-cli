# service.py
# ==================================================
# standard
from typing import List
# requirements
import numpy as np
import pandas as pd
# defined
from utils.optimization import Optimization
from utils.plotting import Plotting
from utils.frameops import FrameOps
# --------------------------------------------------

class DataSource(object):
    
    @staticmethod
    def yf_download_historical(filename: str, tickers: List[str], start_date: str, end_date: str) -> None:
        '''
        Download historical price data from Yahoo Finance.
        
        This function retrieves daily historical data for the given list of 
        tickers between the specified start and end dates, and saves the 
        results into the downloads folder as a file.
        
        :param filename:
            Name of the output file (e.g., ``"data.csv"``) where the 
            historical data will be saved.
        :type filename: str
        
        :param tickers:
            List of ticker symbols to download data for.
        :type tickers: List[str]
        
        :param start_date:
            Start date for the historical data in format ``"YYYY-MM-DD"``.
        :type start_date: str
        
        :param end_date:
            End date for the historical data in format ``"YYYY-MM-DD"``.
        :type end_date: str
        
        :return:
            None. The data is saved to a file in the downloads folder.
        :rtype: None
        '''
        df_data = FrameOps.yf_download_historical(tickers, start_date, end_date)
        df_data.to_csv(f := '../downloads/{}'.format(filename))
        print('Downloaded Yahoo Finance data to: {}'.format(f))
        return None
    
    @staticmethod
    def parse_investing_csv(filename: str, dir_path: str) -> None:
        '''
        Parse and consolidate raw CSV files from Investing.com.
        
        This function reads multiple raw CSV files located in the specified 
        directory (``dir_path``), cleans and parses the data, and joins them 
        into a single consolidated CSV file. The final file is saved in the 
        downloads folder with the given ``filename``.
        
        :param filename:
            Name of the output CSV file (e.g., ``"merged_data.csv"``) that 
            will store the consolidated dataset.
        :type filename: str
        
        :param dir_path:
            Path to the folder containing the raw CSV files downloaded from 
            Investing.com.
        :type dir_path: str
        
        :return:
            None. The consolidated CSV file is written to the downloads folder.
        :rtype: None
        '''
        df_data = FrameOps.read_investing_csv(dir_path)
        df_data.to_csv(f := '../downloads/{}'.format(filename))
        print('Parsed Investing data to: {}'.format(f))
        return None
    
    @staticmethod
    def parse_nasdaq_csv(filename:str, dir_path: str) -> None:
        '''
        Parse and consolidate raw CSV files from Nasdaq.com.
        
        This method reads multiple raw CSV files located in the specified 
        directory (``dir_path``), processes and parses the data, and merges 
        them into a single consolidated CSV file. The resulting file is 
        saved in the downloads folder under the given ``filename``.
        
        :param filename:
            Name of the output CSV file (e.g., ``"nasdaq_data.csv"``) that 
            will contain the consolidated dataset.
        :type filename: str
        
        :param dir_path:
            Path to the folder containing the raw CSV files downloaded from 
            Nasdaq.com.
        :type dir_path: str
        
        :return:
            None. The consolidated CSV file is saved in the downloads folder.
        :rtype: None
        '''
        df_data = FrameOps.read_nasdaq_csv(dir_path)
        df_data.to_csv(f := '../downloads/{}'.format(filename))
        print('Parsed Nasdaq data to: {}'.format(f))
        return None

class Analysis(object):
    
    @staticmethod
    def daily_log_returns(assets_price: pd.DataFrame) -> pd.DataFrame:
        '''
        Compute daily log returns of asset prices.
        
        This method calculates the logarithmic daily returns of each asset 
        in the given price DataFrame using the formula:
        
        .. math::
        
            r_t = \\ln \\left( \\frac{P_t}{P_{t-1}} \\right)
        
        :param assets_price:
            DataFrame containing asset prices, where rows represent dates 
            and columns represent different assets.
        :type assets_price: pd.DataFrame
        
        :return:
            DataFrame of daily log returns with the same shape as the input, 
            excluding the first row (since returns cannot be computed for it).
        :rtype: pd.DataFrame
        '''
        return np.log(assets_price).diff().dropna()
    
    @classmethod
    def annualized_sharpe_ratio(cls, file_path: str) -> None:
        '''
        Compute the annualized Sharpe ratio for selected assets.
        
        This method loads historical asset price data from the specified 
        file, calculates daily returns, and derives the annualized Sharpe 
        ratio using a predefined risk-free rate. The Sharpe ratio measures 
        risk-adjusted performance by comparing excess return to volatility.
        
        :param file_path:
            Path to the file (CSV) containing historical asset price data 
            for the selected assets.
        :type file_path: str
        
        :return:
            None. The computed Sharpe ratio(s) are printed.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        
        sharpe_ratios = Optimization.annualized_sharpe_ratio(daily_returns)
        sharpe_ratios.name = 'Sharpe Ratio'
        sharpe_ratios.index.name = 'Asset'
        
        print(sharpe_ratios.to_frame().to_markdown())
        return None
    
    @classmethod
    def annualized_sortino_ratio(cls, file_path: str) -> None:
        '''
        Compute the annualized Sortino ratio for selected assets.
        
        This method loads historical asset price data from the specified 
        file, calculates daily returns, and derives the annualized Sortino 
        ratio using a predefined risk-free rate. The Sortino ratio is a 
        variation of the Sharpe ratio that penalizes only downside volatility, 
        making it a more focused measure of downside risk-adjusted performance.
        
        :param file_path:
            Path to the file (CSV) containing historical asset price 
            data for the selected assets.
        :type file_path: str
        
        :return:
            None. The computed Sortino ratio(s) are printed.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        sortino_ratios = Optimization.annualized_sortino_ratio(daily_returns)
        sortino_ratios.name = 'Sortino Ratio'
        sortino_ratios.index.name = 'Asset'
        print(sortino_ratios.to_frame().to_markdown())
        return None
    
    @classmethod
    def estimate_assets_beta(cls, file_path: str, benchmark_asset: str) -> None:
        '''
        Estimate the beta of selected assets relative to a benchmark.
        
        This method loads historical daily price data for a set of assets 
        and a benchmark asset (representing the market portfolio) from the 
        specified file. It then computes the beta of each asset, which 
        measures the sensitivity of the asset's returns to the benchmark's 
        returns:
        
        .. math::
            
            \beta_i = \frac{\text{Cov}(R_i, R_m)}{\text{Var}(R_m)}
        
        where :math:`R_i` is the return of asset *i* and :math:`R_m` is the 
        return of the benchmark (market portfolio).
        
        :param file_path:
            Path to the file (CSV) containing daily price data 
            for the assets and the benchmark.
        :type file_path: str
        
        :param benchmark_asset:
            Ticker or column name of the benchmark asset representing the 
            market portfolio.
        :type benchmark_asset: str
        
        :return:
            None. The estimated beta values are printed.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        benchmark_returns = daily_returns[benchmark_asset]
        assets_returns = daily_returns.drop(columns=benchmark_asset)
        
        assets_beta = pd.Series(Optimization.estimate_assets_beta(assets_returns, benchmark_returns))
        assets_beta.name = 'Beta'
        assets_beta.index.name = 'Asset'
        
        print(assets_beta.to_frame().to_markdown())
        return None
    
    @classmethod
    def estimate_jensen_alpha(cls, file_path: str, benchmark_asset: str) -> None:
        '''
        Estimate the Jensen's alpha of selected assets relative to a benchmark.
        
        This method loads historical daily price data for a set of assets and 
        a benchmark asset (representing the market portfolio) from the specified 
        file. It first computes the beta of each asset relative to the benchmark, 
        then derives the expected return using the Capital Asset Pricing Model 
        (CAPM). Jensen's alpha is calculated as the difference between the 
        actual realized return and the CAPM-expected return:
        
        .. math::
            
            \\alpha_i = R_i - \\left[ R_f + \\beta_i \\, (R_m - R_f) \\right]
        
        where :math:`R_i` is the actual return of asset *i*, 
        :math:`R_f` is the risk-free rate, 
        :math:`\\beta_i` is the beta of asset *i*, 
        and :math:`R_m` is the return of the benchmark (market portfolio).
        
        :param file_path:
            Path to the file (CSV) containing daily price data 
            for the assets and the benchmark.
        :type file_path: str
        
        :param benchmark_asset:
            Ticker or column name of the benchmark asset representing the 
            market portfolio.
        :type benchmark_asset: str
        
        :return:
            None. The estimated Jensen's alpha values are printed.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        benchmark_returns = daily_returns[benchmark_asset]
        assets_returns = daily_returns.drop(columns=benchmark_asset)
        
        assets_beta = Optimization.estimate_assets_beta(assets_returns, benchmark_returns)
        assets_jensen = Optimization.estimate_jensen_alpha(assets_beta, assets_returns, benchmark_returns)
        assets_jensen = assets_jensen.apply(lambda s: '{:.3f} %' .format(s * 100))
        assets_jensen.name = 'Jensen Alpha'
        assets_jensen.index.name = 'Asset'
        
        print(assets_jensen.to_frame().to_markdown())
        return None
    
    @classmethod
    def optimize_portfolio(cls, file_path: str) -> None:
        '''
        Optimize a portfolio based on historical asset prices.
        
        This method loads asset price data from the given file path,
        computes returns and risk measures, and determines the optimal
        portfolio allocation according to the chosen optimization strategy
        (maximizing Sharpe ratio).
        
        :param file_path:
            Path to the file containing asset price data (CSV).
        :type file_path: str
        
        :return:
            None. Results are printed.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        
        mean_returns = Optimization.assets_mean_return(daily_returns)
        cov_matrix = Optimization.assets_covar_matrix(daily_returns)
        optimal_weights = Optimization.optimize_portfolio(mean_returns, cov_matrix)
        
        opt_return, opt_std = Optimization.portfolio_performance(optimal_weights, mean_returns, cov_matrix)
        
        print('Optimal Portfolio Allocation')
        print('==' * 20)
        
        print('-> Assets and Weights:')
        for a, w in zip(mean_returns.index, optimal_weights):
            print(f'   {a.ljust(8)} : {w*100:6.2f} %')
        
        print('--' * 20)
        print(f'Expected Portfolio Return : {opt_return*100:6.3f} %')
        print(f'Expected Portfolio Risk   : {opt_std*100:6.3f} %')
        
        return None
    
    @classmethod
    def plot_feasible_portfolios(cls, file_path: str, num_portfolios: int) -> None:
        '''
        Generate and save a plot of feasible portfolios.
        
        This method simulates a number of random portfolios, computes their 
        expected returns and risks, and visualizes them in a risk-return 
        space.
        
        :param file_path: 
            Path to the file containing asset price data (CSV).
        :type file_path: str
        
        :param num_portfolios: 
            Number of random portfolios to simulate for plotting.
        :type num_portfolios: int
        
        :return: 
            None. The plot is saved to a given file path.
        :rtype: None
        '''
        daily_returns = cls.daily_log_returns(pd.read_csv(file_path, index_col='Date'))
        
        mean_returns = Optimization.assets_mean_return(daily_returns)
        cov_matrix = Optimization.assets_covar_matrix(daily_returns)
        
        portfolios_array = Optimization.generate_portfolios(num_portfolios, mean_returns, cov_matrix)
        return Plotting.feasible_portfolios(portfolios_array)
