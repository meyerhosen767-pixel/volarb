"""
Rough Bergomi for superior short-skew (Hurst ~0.1-0.2).
Uses fractional Brownian motion approx.
"""

import numpy as np
from scipy.special import gamma

class RoughBergomi:
    def __init__(self, H=0.15, eta=1.9):  # Hurst parameter, vol-of-vol
        self.H = H
        self.eta = eta

    def rough_vol(self, T: float, xi0: float = 0.04) -> float:
        """Generate rough vol path at time T."""
        # Simplified: vol ~ xi0 * (T)^{H - 0.5} * gamma func approx
        return np.sqrt(xi0) * (T ** (self.H - 0.5)) * gamma(0.5 - self.H)

    def call_price(self, S: float, K: float, T: float, r=0.05, q=0.015) -> float:
        """Approx price under rBergomi (log-normal with rough vol)."""
        vol = self.rough_vol(T)
        d1 = (np.log(S/K) + (r - q + 0.5*vol**2)*T) / (vol*np.sqrt(T))
        d2 = d1 - vol * np.sqrt(T)
        return S * np.exp(-q*T) * norm.cdf(d1) - K * np.exp(-r*T) * norm.cdf(d2)

    def implied_vol(self, price: float, S: float, K: float, T: float) -> float:
        # Newton solve for sigma such that BS(sigma) = price
        def bs_diff(sigma):
            vol = self.rough_vol(T, sigma**2)
            d1 = (np.log(S/K) + (r - q + 0.5*vol**2)*T) / (vol*np.sqrt(T))
            d2 = d1 - vol * np.sqrt(T)
            bs_price = S * np.exp(-q*T) * norm.cdf(d1) - K * np.exp(-r*T) * norm.cdf(d2)
            return bs_price - price
        return newton(bs_diff, 0.2)