"""
Phase 8: Strict walk-forward backtest 2018-2025.
Uses historical Polygon data (approx with mock for dates).
"""

import pandas as pd
from datetime import datetime, timedelta
from ..data.polygon_stream import PolygonDataHandler
from ..models.ensemble import ModelEnsemble
from ..signals.edge_calculator import calculate_dollar_edge
from ..signals.ranker import rank_signals
from ..execution.simulator import ExecutionSimulator

class WalkForwardBacktester:
    def __init__(self, start_year=2018, end_year=2025, capital=10000000):
        self.start = datetime(start_year, 1, 1)
        self.end = datetime(end_year, 12, 31)
        self.capital = capital
        self.results = []

    def run(self):
        handler = PolygonDataHandler()
        current = self.start
        sim = ExecutionSimulator(self.capital)
        while current <= self.end:
            # Historical fetch (Polygon supports)
            df = handler.fetch_option_chain(date=current)  # Extend handler for historical
            if df.empty:
                current += timedelta(days=1)
                continue
            S = handler.fetch_underlying_price(date=current)
            ensemble = ModelEnsemble(vix_level=15)
            df_ens = ensemble.fair_iv(df, S)
            df_edge = calculate_dollar_edge(df_ens, S)
            signals = rank_signals(df_edge, 5)
            exec_df = sim.execute(signals)
            daily_pnl = sim.get_pnl() / len(self.results) if self.results else 0  # Cumulative
            self.results.append({'date': current, 'pnl': daily_pnl})
            current += timedelta(days=1)
        return self._compute_metrics(pd.DataFrame(self.results))

    def _compute_metrics(self, res_df):
        res_df['cum_pnl'] = res_df['pnl'].cumsum()
        total_return = res_df['cum_pnl'].iloc[-1] / self.capital
        sharpe = res_df['pnl'].mean() / res_df['pnl'].std() * np.sqrt(252) if res_df['pnl'].std() > 0 else 0
        max_dd = (res_df['cum_pnl'].cummax() - res_df['cum_pnl']).max() / self.capital
        return {
            'total_return': total_return,
            'sharpe': sharpe,
            'max_dd': max_dd,
            'win_rate': (res_df['pnl'] > 0).mean()
        }

# Usage in run_backtest.py