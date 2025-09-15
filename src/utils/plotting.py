# .utils/plotting.py
# ==================================================
# standard
from uuid import uuid4
# requirements
import numpy as np
import matplotlib.pyplot as plt
# --------------------------------------------------

class Plotting(object):
    
    @staticmethod
    def feasible_portfolios(portfolios_array: np.ndarray) -> None:
        plt.figure(figsize=(10, 7))
        plt.scatter(portfolios_array[1,:], portfolios_array[0,:], c=portfolios_array[2,:], cmap='Greys', marker='o')
        plt.colorbar(label='Sharpe Ratio')
        plt.xlabel('Risk (Standard Deviation)')
        plt.ylabel('Return')
        plt.title('Feasible Portfolios')
        plt.savefig(f := '../temp/{}.png'.format(str(uuid4()).split('-')[-1]))
        
        print('Image saved at: {}'.format(f))
        return None
