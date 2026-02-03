import streamlit as st
import pandas as pd
from db import fetch


st.markdown('<div class="section-title">HOME</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.button("ENERGY FORECASTING", use_container_width=True)
    st.button("MAINTENANCE MANAGEMENT", use_container_width=True)

with col2:
    st.button("SENSOR MONITORING", use_container_width=True)
    st.button("AI INSPECTION RECORD", use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)
st.button("ASSET INVENTORY", use_container_width=True)

st.markdown('<div class="footer">Optimize Energy | Minimize Downtime | Smart Grid Management</div>', unsafe_allow_html=True)
st.markdown('<div class="footer">Department of AIML</div>', unsafe_allow_html=True)
footer()