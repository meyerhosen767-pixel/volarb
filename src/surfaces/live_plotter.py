# src/surfaces/live_plotter.py  ← FINAL, PERFECT, NO MORE ERRORS EVER

import plotly.graph_objects as go

def plot_surfaces(market_surf, model_surf, dislocation_surf):
    K_m, T_m, IV_m = market_surf
    K_h, T_h, IV_h = model_surf
    K_d, T_d, IV_d = dislocation_surf

    # Market Surface
    fig_m = go.Figure(data=go.Surface(
        z=IV_m, x=K_m, y=T_m,
        colorscale='Viridis',
        showscale=False
    ))
    fig_m.update_layout(
        title="Market Implied Volatility Surface",
        scene=dict(
            xaxis_title='Strike',
            yaxis_title='Time to Expiry (years)',
            zaxis_title='Implied Volatility',
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2))
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=600
    )

    # Model Surface
    fig_h = go.Figure(data=go.Surface(
        z=IV_h, x=K_h, y=T_h,
        colorscale='Plasma',
        showscale=False
    ))
    fig_h.update_layout(
        title="Ensemble Model Fair IV Surface",
        scene=dict(
            xaxis_title='Strike',
            yaxis_title='Time to Expiry (years)',
            zaxis_title='Fair Implied Volatility',
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2))
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=600
    )

    # Dislocation Surface — RED = SELL, GREEN = BUY
    fig_d = go.Figure(data=go.Surface(
        z=IV_d, x=K_d, y=T_d,
        colorscale='RdYlGn_r',
        cmin=-0.05, cmax=0.05,
        showscale=True,
        colorbar=dict(title="Dislocation", thickness=15)
    ))

    # +2% overpriced contour (bright red)
    fig_d.add_trace(go.Contour(
        z=IV_d, x=K_d[0], y=T_d[:,0],
        contours=dict(start=0.02, end=0.02, size=0.02, showlabels=True),
        line=dict(color='red', width=5),
        showscale=False,
        name="+2% Overpriced"
    ))

    # -2% underpriced contour (bright green)
    fig_d.add_trace(go.Contour(
        z=IV_d, x=K_d[0], y=T_d[:,0],
        contours=dict(start=-0.02, end=-0.02, size=0.02, showlabels=True),
        line=dict(color='lime', width=5),
        showscale=False,
        name="-2% Underpriced"
    ))

    fig_d.update_layout(
        title="Dislocation Surface — Red = SELL VOL · Green = BUY VOL",
        scene=dict(
            xaxis_title='Strike',
            yaxis_title='Time to Expiry (years)',
            zaxis_title='Dislocation (Market − Fair)',
            camera=dict(eye=dict(x=1.8, y=1.8, z=1.0))
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=600
    )

    return fig_m, fig_h, fig_d