# constants.py
# ==================================================
# requirements
import yaml
from loguru import logger
# --------------------------------------------------

variables_yaml = '../variables.yaml'

with open(variables_yaml, 'r') as y:
    try:
        var_yaml = yaml.safe_load(y)
    except yaml.YAMLError as exc:
        logger.critical(exc)

class Variables(object):
    
    def __init__(self, **kwargs) -> None:
        
        self.RISK_FREE_RATE = kwargs.get('RISK_FREE_RATE')
        self.TRADING_DAYS_YEAR = kwargs.get('TRADING_DAYS_YEAR')
        self.MINIMUM_WEIGHT = kwargs.get('MINIMUM_WEIGHT')
        self.MAXIMUM_WEIGHT = kwargs.get('MAXIMUM_WEIGHT')
        self.YF_START_DATE = kwargs.get('YF_START_DATE')
        self.YF_END_DATE = kwargs.get('YF_END_DATE')
        self.YF_TICKERS = kwargs.get('YF_TICKERS')

var = Variables(**var_yaml)
