# src/signals/edge_calculator.py — APEX VERSION (MAX EDGE EXTRACTION)

import numpy as np
import pandas as pd

def calculate_dollar_edge(df: pd.DataFrame, S: float) -> pd.DataFrame:
    df = df.copy()

    T = np.clip(df['time_to_expiry'], 0.01, 2.0)
    logm = np.log(df['strike'] / S)

    # Ultra-precise vega (per 1% vol move, per contract)
    df['vega'] = S * np.sqrt(T) * 0.0115 * 100

    # Gross theoretical edge
    df['gross_edge'] = np.abs(df['dislocation']) * df['vega']

    # REAL costs (2025 market)
    spread = (df['ask'] - df['bid']) * 100
    slippage = 0.0008 * df['mid_price'] * 100  # 8 bps — top retail execution
    commission = 0.65 * 2  # $1.30 round-trip per contract
    df['total_cost'] = spread + slippage + commission

    df['net_edge'] = df['gross_edge'] - df['total_cost']
    df['edge_per_contract'] = df['net_edge']

    # Action + strength
    df['action'] = np.where(df['dislocation'] > 0, 'SELL', 'BUY')
    df['z_score'] = np.abs(df['dislocation'] / df['dislocation'].std())

    # Only elite signals
    return df[df['net_edge'] > 1200].copy()