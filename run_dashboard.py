"""
One-click live dashboard.
"""

import streamlit as st
from src.dashboard.app import *  # Runs the app

if __name__ == "__main__":
    # Streamlit runs app.py directly, but this launches it
    print("Run: streamlit run src/dashboard/app.py")