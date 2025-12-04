# src/signals/ranker.py

import pandas as pd

def rank_signals(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Return top N signals by net dollar edge."""
    return df.nlargest(top_n, 'net_edge').reset_index(drop=True)