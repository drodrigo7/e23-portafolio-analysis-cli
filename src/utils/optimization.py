# optimization.py
# ==================================================
# standard
from typing import Dict, Tuple
# requirements
import numpy as np
import pandas as pd
from scipy.optimize import minimize
# defined
from constants.constants import var
# --------------------------------------------------

class Optimization(object):
    
    @staticmethod
    def portfolio_performance(weights, mean_returns: float, cov_matrix: pd.DataFrame) -> Tuple[float, float]:
        port_return = np.sum(mean_returns * weights)
        port_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        return port_return, port_std
    
    @staticmethod
    def negative_sharpe(weights, mean_returns: float, cov_matrix: pd.DataFrame) -> float:
        portfolio_return = np.dot(weights, mean_returns)
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        return -((portfolio_return - var.RISK_FREE_RATE) / portfolio_volatility)
    
    @classmethod
    def optimize_portfolio(cls, mean_returns: float, cov_matrix: pd.DataFrame) -> np.ndarray:
        num_assets = len(mean_returns)
        args = (mean_returns, cov_matrix)
        constraints = ({'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1})
        bounds = tuple((var.MINIMUM_WEIGHT, var.MAXIMUM_WEIGHT) for _ in range(num_assets))
        initial_weights = np.array([1/num_assets] * num_assets)
        
        minimize_kwargs = dict(args=args, method='SLSQP', bounds=bounds, constraints=constraints)
        optimal_result = minimize(cls.negative_sharpe, initial_weights, **minimize_kwargs)
        optimal_weights = optimal_result.x
        return optimal_weights
    
    @classmethod
    def generate_portfolios(cls, num_portfolios: int, mean_returns: float, cov_matrix: pd.DataFrame) -> np.ndarray:
        print('Simulating {} portfolios...'.format(num_portfolios))
        print('==' * 20)
        
        results = np.zeros((3, num_portfolios))
        for i in range(num_portfolios):
            weights = np.random.random(len(mean_returns))
            weights /= np.sum(weights)
            portfolio_return, portfolio_stddev = cls.portfolio_performance(weights, mean_returns, cov_matrix)
            results[0,i] = portfolio_return
            results[1,i] = portfolio_stddev
            results[2,i] = (portfolio_return - var.RISK_FREE_RATE) / portfolio_stddev
        
        return results
    
    @classmethod
    def annualized_sharpe_ratio(cls, returns: pd.DataFrame) -> pd.Series:
        mean_returns = cls.assets_mean_return(returns)
        volatility = cls.assets_volatility(returns, sortino=False)
        return ((mean_returns - var.RISK_FREE_RATE) / volatility).sort_values(ascending=0)
    
    @classmethod
    def annualized_sortino_ratio(cls, returns: pd.DataFrame) -> pd.Series:
        mean_returns = cls.assets_mean_return(returns)
        neg_volatility = cls.assets_volatility(returns, sortino=True)
        return ((mean_returns - var.RISK_FREE_RATE) / neg_volatility).sort_values(ascending=0)
    
    @staticmethod
    def estimate_assets_beta(assets_returns: pd.DataFrame, benchmark_returns: pd.Series) -> Dict[str, float]:
        assets_beta = {}
        for a in assets_returns.columns:
            covariance_matrix = np.cov(assets_returns[a], benchmark_returns)
            assets_beta[a] = covariance_matrix[0, 1] / covariance_matrix[1, 1]
        return {k: float(v) for k,v in assets_beta.items()}
    
    @staticmethod
    def estimate_jensen_alpha(assets_beta: Dict[str, float], assets_returns: pd.DataFrame, benchmark_returns: pd.Series) -> pd.Series:
        market_excess_return = (np.exp(np.mean(benchmark_returns) * var.TRADING_DAYS_YEAR) - 1) - var.RISK_FREE_RATE
        mean_assets_returns = np.exp(assets_returns.mean() * var.TRADING_DAYS_YEAR) - 1
        return (mean_assets_returns - (var.RISK_FREE_RATE + np.array([v for v in assets_beta.values()]) * market_excess_return)).sort_values(ascending=0)
    
    @staticmethod
    def assets_mean_return(returns: pd.DataFrame) -> pd.Series:
        return np.exp(returns.mean() * var.TRADING_DAYS_YEAR) - 1
    
    @staticmethod
    def assets_volatility(returns: pd.DataFrame, *, sortino: bool) -> pd.Series:
        if sortino:
            return np.sqrt(np.minimum(returns, 0).var(ddof=0) * var.TRADING_DAYS_YEAR)
        return np.sqrt(returns.var(ddof=0) * var.TRADING_DAYS_YEAR)
    
    @staticmethod
    def assets_covar_matrix(returns: pd.DataFrame) -> pd.DataFrame:
        return returns.cov() * var.TRADING_DAYS_YEAR
