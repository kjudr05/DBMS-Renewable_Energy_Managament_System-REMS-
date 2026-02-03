import streamlit as st
import pandas as pd
from db import fetch

asset_id = st.text_input("ASSET ID")

if st.button("SEARCH"):
    query = "SELECT * FROM MAINTENANCE WHERE ASSET_ID = %s"
    st.dataframe(pd.DataFrame(fetch(query, (asset_id,))), use_container_width=True)
footer()