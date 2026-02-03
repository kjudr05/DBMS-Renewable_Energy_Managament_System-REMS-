import streamlit as st
import pandas as pd
from db import fetch

from db import fetch

st.markdown("## ENERGY FORECASTING")

discom = st.text_input("DISCOM ID")
asset_type = st.text_input("ASSET TYPE")

if st.button("SEARCH"):
    query = """
    SELECT DF.* FROM DYNAMIC_FORECAST DF
    JOIN ASSET_INVENTORY AI
    ON DF.FORECAST_ASSET_ID = AI.Asset_Id
    WHERE AI.Operation_status = 'ACTIVE'
    """
    st.dataframe(pd.DataFrame(fetch(query)), use_container_width=True)

st.caption("*ONLY ACTIVE ASSETS SHOWN")
footer()