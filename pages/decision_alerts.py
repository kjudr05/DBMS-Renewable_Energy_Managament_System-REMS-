import streamlit as st
import pandas as pd
from db import fetch

forecast_id = st.text_input("FORECAST ID")

if st.button("SEARCH"):
    query = """
    SELECT DEA.* FROM DECISION_ENGINE_ALERT DEA
    JOIN DECISION D ON DEA.Alert_Id = D.ALERT_ID
    WHERE D.FORECAST_ID = %s
    """
    st.dataframe(pd.DataFrame(fetch(query, (forecast_id,))), use_container_width=True)
footer()