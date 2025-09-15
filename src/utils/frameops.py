# .utils/frameops.py
# ==================================================
# standard
import os
from typing import List
# requirements
import pandas
import yfinance as yf
# --------------------------------------------------

class FrameOps(object):
    
    @staticmethod
    def yf_download_historical(tickers: List[str], start_date: str, end_date: str) -> pandas.DataFrame:
        return yf.download(tickers, start=start_date, end=end_date, auto_adjust=True)['Close']
    
    @staticmethod
    def read_investing_csv(dir_path: str) -> pandas.DataFrame:
        rd_dir = dir_path.strip('/')
        ap_func = lambda rd_dir, f: {'path': f'{rd_dir}/{f}', 'code': f.split('.')[0]}
        investing_files = [ap_func(rd_dir, f) for f in os.listdir(rd_dir)]
        
        data = pandas.DataFrame()
        for f in investing_files:
            _df = pandas.read_csv(f['path'], usecols=['Date', 'Price'], thousands=',')
            _df = _df.rename(columns={'Price': f['code']})
            _df['Date'] = pandas.to_datetime(_df['Date'], format='%m/%d/%Y')
            _df = _df.set_index('Date').sort_index()
            data = pandas.concat([data, _df], axis=1)
        return data.dropna()
    
    @staticmethod
    def read_nasdaq_csv(dir_path: str) -> pandas.DataFrame:
        rd_dir = dir_path.strip('/')
        ap_func = lambda rd_dir, f: {'path': f'{rd_dir}/{f}', 'code': f.split('.')[0]}
        investing_files = [ap_func(rd_dir, f) for f in os.listdir(rd_dir)]
        
        data = pandas.DataFrame()
        for f in investing_files:
            _df = pandas.read_csv(f['path'], usecols=['Date', 'Close/Last'])
            _df = _df.rename(columns={'Close/Last': f['code']})
            _df['Date'] = pandas.to_datetime(_df['Date'], format='%m/%d/%Y')
            _df = _df.set_index('Date').sort_index()
            data = pandas.concat([data, _df], axis=1)
        return data.dropna()
