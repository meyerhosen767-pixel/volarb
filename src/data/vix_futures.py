"""
VIX futures curve for fair-value overlay.
"""

from polygon import RESTClient
import pandas as pd

class VIXOverlay:
    def __init__(self, api_key):
        self.client = RESTClient(api_key=api_key)

    def get_vix_curve(self) -> pd.DataFrame:
        """Fetch /VX futures curve and compute constant maturity vol."""
        tickers = [f"VX{datetime.now().strftime('%y%m') + str(i).zfill(2)}" for i in range(1, 10)]  # Next 9 months
        curve = []
        for ticker in tickers:
            aggs = self.client.get_aggs(ticker, 1, "day", limit=1)
            if aggs:
                curve.append({'ticker': ticker, 'price': aggs[0].close})
        df = pd.DataFrame(curve)
        df['implied_vol'] = np.log(df['price'] / 100) * np.sqrt(365 / 30)  # Rough to vol
        return df