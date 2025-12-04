"""
Liquidity and arbitrage-free filters.
"""

import numpy as np
import pandas as pd

def calendar_arbitrage_free(df: pd.DataFrame) -> pd.DataFrame:
    """Remove calendar arb: ensure no butterfly arb across expiries."""
    # Simplified: check for positive calendar spreads
    df = df.sort_values(['strike', 'time_to_expiry'])
    # Group by strike, check consecutive T for increasing prices (rough)
    groups = df.groupby('strike')
    valid_groups = []
    for _, group in groups:
        group = group.sort_values('time_to_expiry')
        prices_increasing = np.all(np.diff(group['mid_price']) >= 0)
        if prices_increasing:
            valid_groups.append(group)
    return pd.concat(valid_groups) if valid_groups else df

def smile_consistent(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure no static arb in smile (e.g., convex IV)."""
    # Check butterfly arb condition: IV convex in log-moneyness
    df['log_moneyness'] = np.log(df['strike'] / df['underlying_price'])
    # Second derivative approx >0 for convexity
    df['iv_convex'] = df.groupby('time_to_expiry')['implied_volatility'].diff().diff() > 0
    return df[df['iv_convex'].fillna(True)]