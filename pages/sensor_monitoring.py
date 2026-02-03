import streamlit as st
import pandas as pd
from db import fetch

asset_type = st.text_input("ASSET TYPE")

if st.button("SEARCH"):
    query = """
    SELECT SD.* FROM SENSOR_DATA SD
    JOIN ASSET_INVENTORY AI
    ON SD.ASSET_ID = AI.Asset_Id
    WHERE AI.Asset_type = %s
    """
    st.dataframe(pd.DataFrame(fetch(query, (asset_type,))), use_container_width=True)
footer()