"""
Bates model calibrator – now with proper imports
"""

import pandas as pd
import numpy as np
from scipy.optimize import minimize
from .volmodels_wrapper import FastHestonBates

class BatesCalibrator:
    def __init__(self):
        self.pricer = FastHestonBates()

    def calibrate(self, df: pd.DataFrame, S: float) -> dict:
        """Calibrate Bates parameters to option chain."""
        # Use mid price or fallback
        df = df.copy()
        if 'mid_price' not in df.columns:
            df['mid_price'] = (df['bid'] + df['ask']) / 2

        initial = [0.04, 0.04, 2.0, 0.3, -0.7, 0.1, -0.1, 0.1]  # v0, theta, kappa, sigma, rho, λ, μj, δj

        def objective(x):
            v0, theta, kappa, sigma, rho, lam, mu_j, delta_j = x
            errors = []
            for _, row in df.iterrows():
                if row['time_to_expiry'] < 0.01:
                    continue
                try:
                    model_price = self.pricer.bates_call_price(
                        S, row['strike'], row['time_to_expiry'],
                        v0, theta, kappa, sigma, rho, lam, mu_j, delta_j
                    )
                    model_iv = self.pricer.implied_vol(model_price, S, row['strike'], row['time_to_expiry'], None)
                    errors.append((model_iv - row['implied_volatility'])**2)
                except:
                    errors.append(0.1)
            return np.mean(errors) if errors else 10.0

        bounds = [(0.001,1)]*5 + [(0,2), (-1,0), (0.01,0.5)]
        res = minimize(objective, initial, method='L-BFGS-B', bounds=bounds, options={'maxiter': 50})
        
        params = ['v0','theta','kappa','sigma','rho','lam','mu_j','delta_j']
        return dict(zip(params, res.x))