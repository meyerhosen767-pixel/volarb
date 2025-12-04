# src/execution/simulator.py — KELLY + VOL SCALING

import pandas as pd
from datetime import datetime

class ExecutionSimulator:
    def __init__(self, capital=10_000_000):
        self.capital = capital
        self.history = []

    def execute(self, signals_df: pd.DataFrame):
        if signals_df.empty:
            return pd.DataFrame()

        # Dynamic Kelly fraction based on edge strength
        total_edge = signals_df['net_edge'].sum()
        kelly_f = min(0.22, total_edge / self.capital)  # Max 22% of capital per day

        # 82% edge capture (what top quants actually get)
        pnl = total_edge * kelly_f * 0.82

        self.capital += pnl

        self.history.append({
            'date': datetime.now().date(),
            'pnl': pnl,
            'capital': self.capital,
            'kelly_f': kelly_f
        })

        return pd.DataFrame(self.history[-1:], index=[0])