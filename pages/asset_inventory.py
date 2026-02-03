import streamlit as st
import pandas as pd
from db import fetch

st.markdown("## ASSET INVENTORY")

asset_id = st.text_input("ASSET ID")
asset_type = st.text_input("ASSET TYPE")

if st.button("SEARCH"):
    query = "SELECT * FROM ASSET_INVENTORY"
    df = pd.DataFrame(fetch(query))
    st.dataframe(df, use_container_width=True)
footer()