"""
Phase 6: CVXPY optimizer for portfolio.
"""

import cvxpy as cp
import numpy as np

def optimize_portfolio(signals: np.ndarray, vega_limits: dict) -> np.ndarray:
    """Max edge s.t. risk limits."""
    n = len(signals)
    edge = signals[:, 0]  # Edge vector
    vega_expos = signals[:, 1:]  # Vega per expiry etc.

    w = cp.Variable(n)
    ret = edge @ w
    risk = cp.quad_form(w, vega_expos @ vega_expos.T)  # VaR proxy
    constraints = [
        cp.sum(w) == 1,
        w >= 0,
        risk <= vega_limits['max_var'],
        cp.sum(np.abs(vega_expos @ w)) <= vega_limits['max_net_vega']
    ]
    prob = cp.Problem(cp.Maximize(ret), constraints)
    prob.solve()
    return w.value if prob.status == 'optimal' else np.ones(n) / n