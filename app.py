import streamlit as st
import pandas as pd
import requests
from db import fetch, execute
import pandas as pd
import matplotlib.pyplot as plt


from streamlit_cookies_manager import EncryptedCookieManager

# -----------------------------
# COOKIE MANAGER (LOGIN PERSISTENCE)
# -----------------------------
cookies = EncryptedCookieManager(
    prefix="rems_",
    password="rems_secure_key_123"
)

if not cookies.ready():
    st.stop()


# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="REMS",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# LOAD STYLES
# -----------------------------
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# -----------------------------
# SESSION STATE
# -----------------------------
if "page" not in st.session_state:
    st.session_state.page = "login"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "email" not in st.session_state:
    st.session_state.email = ""

if "otp" not in st.session_state:
    st.session_state.otp = ""

# -----------------------------
# RESTORE LOGIN FROM COOKIE
# -----------------------------
if "authenticated" in st.session_state:
    if cookies.get("authenticated") == "true":
        st.session_state.authenticated = True


# -----------------------------
# HEADER
# -----------------------------
def header():
    col1, col2 = st.columns([1, 6])
    with col1:
        st.image("rvce_logo.png", width=350)
    with col2:
        st.markdown(
            "<h2 style='margin-top:25px;'>Renewable Energy Management System "
            "<span style='color:#6aa84f'>(REMS)</span></h2>",
            unsafe_allow_html=True
        )
    st.markdown("<hr>", unsafe_allow_html=True)



# footer class
def fixed_footer_css():
    st.markdown("""
        <style>
        .footer-text {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background-color: #f1f4f8;
            color: #000;
            text-align: center;
            padding: 12px 0;
            font-size: 14px;
            z-index: 9999;
            border-top: 1px solid #d0d0d0;
        }

        .footer-text .dept {
            font-weight: 600;
            color: black;
        }

        /* Prevent content from hiding behind footer */
        .block-container {
            padding-bottom: 90px;
        }
        </style>
    """, unsafe_allow_html=True)


# -----------------------------
# FOOTER (FIXED)
# -----------------------------
def footer():
    fixed_footer_css()
    st.markdown(
        """
        <div class="footer-text">
            Optimize Energy &nbsp; | &nbsp; Minimize Downtime &nbsp; | &nbsp; Smart Grid Management
            <br><br>
            <span class="dept">
                Department of AIML
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )


# -----------------------------
# LOGIN PAGE
# -----------------------------
def login_page():
    header()
    st.markdown("### LOGIN")

    st.session_state.email = st.text_input(
        "Email Address",
        value=st.session_state.email
    )

    st.session_state.otp = st.text_input(
    "OTP",
    type="password",
    value=st.session_state.otp
)


    col1, col2 = st.columns(2)

    with col1:
        if st.button("SEND OTP"):
            if st.session_state.email:
                requests.post(
                    "http://localhost:5000/send-otp",
                    json={"email": st.session_state.email}
                )
                st.success("OTP sent to email")
            else:
                st.warning("Enter email")

    with col2:
        if st.button("LOGIN"):
            res = requests.post(
                "http://localhost:5000/verify-otp",
                json={
                    "email": st.session_state.email,
                    "otp": st.session_state.otp
                }
            )

            if res.status_code == 200:
                st.session_state.authenticated = True
                st.session_state.page = "home"
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Invalid or expired OTP")


    footer()

# -----------------------------
# HOME PAGE (FINAL DASHBOARD)
# -----------------------------
def home_page():
    header()

    # Top row
    c1, _, c3 = st.columns([4, 1, 4])
    with c1:
        if st.button("ENERGY FORECASTING", use_container_width=True):
            st.session_state.page = "energy_forecasting"
            st.rerun()
    with c3:
        if st.button("SENSOR MONITORING", use_container_width=True):
            st.session_state.page = "sensor"
            st.rerun()

    # Center
    _, c_mid, _ = st.columns([5, 2, 5])
    with c_mid:
        if st.button("ASSET INVENTORY", use_container_width=True):
            st.session_state.page = "asset"
            st.rerun()

    # Bottom row
    c4, _, c6 = st.columns([4, 1, 4])
    with c4:
        if st.button("MAINTENANCE MANAGEMENT", use_container_width=True):
            st.session_state.page = "maintenance"
            st.rerun()
    with c6:
        if st.button("AI INSPECTION RECORD", use_container_width=True):
            st.session_state.page = "inspection"
            st.rerun()

    footer()
# -----------------------------
# ASSET INVENTORY ADD
# -----------------------------
def asset_add_page():
    header()
    st.markdown("## Add New Asset")

    with st.form("add_asset"):
        aid = st.text_input("Asset ID *")
        atype = st.selectbox("Asset Type", ["SOLAR", "WIND"])
        discom = st.text_input("DISCOM ID")
        cap = st.number_input("Rated Capacity", min_value=0.1)
        manu = st.text_input("Manufacturer")
        lat = st.number_input("Latitude", format="%.6f")
        lon = st.number_input("Longitude", format="%.6f")
        status = st.selectbox("Status", ["ACTIVE", "MAINTENANCE", "INACTIVE"])
        date = st.date_input("Installation Date")

        if st.form_submit_button("INSERT ASSET"):
            try:
                execute(
                    """INSERT INTO ASSET_INVENTORY
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (aid, atype, discom, cap, manu, lat, lon, status, date)
                )
                st.success("Asset added successfully")
            except Exception as e:
                st.error(e)

    if st.button("BACK"):
        st.session_state.page = "asset"
        st.rerun()

    footer()

# -----------------------------
# ASSET INVENTORY UDPATE
# -----------------------------
def asset_update_page():
    header()
    st.markdown("## Update Asset")

    asset_id = st.text_input("Asset ID")

    if asset_id:
        record = fetch(
            "SELECT * FROM ASSET_INVENTORY WHERE Asset_Id=%s",
            (asset_id,)
        )

        if record:
            r = record[0]  # dictionary

            with st.form("update_asset"):
                atype = st.selectbox(
                    "Asset Type",
                    ["SOLAR", "WIND"],
                    index=0 if r["Asset_type"] == "SOLAR" else 1
                )

                discom = st.text_input("DISCOM ID", r["DISCOM_Id"])

                cap = st.number_input(
                    "Rated Capacity",
                    value=float(r["Rated_Capacity"])
                )

                manu = st.text_input("Manufacturer", r["Manufacturer"])

                lat = st.number_input(
                    "Latitude",
                    value=float(r["Latitude"]),
                    format="%.6f"
                )

                lon = st.number_input(
                    "Longitude",
                    value=float(r["Longitude"]),
                    format="%.6f"
                )

                status = st.selectbox(
                    "Status",
                    ["ACTIVE", "MAINTENANCE", "INACTIVE"],
                    index=["ACTIVE", "MAINTENANCE", "INACTIVE"].index(
                        r["Operation_status"]
                    )
                )

                date = st.date_input(
                    "Installation Date",
                    r["Installation_date"]
                )

                if st.form_submit_button("UPDATE"):
                    execute(
                        """
                        UPDATE ASSET_INVENTORY
                        SET Asset_type=%s,
                            DISCOM_Id=%s,
                            Rated_Capacity=%s,
                            Manufacturer=%s,
                            Latitude=%s,
                            Longitude=%s,
                            Operation_status=%s,
                            Installation_date=%s
                        WHERE Asset_Id=%s
                        """,
                        (
                            atype,
                            discom,
                            cap,
                            manu,
                            lat,
                            lon,
                            status,
                            date,
                            asset_id
                        )
                    )

                    st.success("Asset updated successfully")

        else:
            st.warning("Asset not found")

    if st.button("BACK"):
        st.session_state.page = "asset"
        st.rerun()

    footer()

# -----------------------------
# ASSET INVENTORY DELETE
# -----------------------------
def asset_delete_page():
    header()
    st.markdown("## Delete Asset")

    asset_id = st.text_input("Asset ID")

    if asset_id:
        if st.button("CONFIRM DELETE"):
            try:
                execute(
                    "DELETE FROM ASSET_INVENTORY WHERE Asset_Id=%s",
                    (asset_id,)
                )
                st.success("Asset deleted successfully")
            except:
                st.error("Cannot delete asset (linked records exist)")

    if st.button("BACK"):
        st.session_state.page = "asset"
        st.rerun()

    footer()



# -----------------------------
# ASSET INVENTORY
# -----------------------------
def asset_inventory_page():
    header()
    st.markdown("### ASSET INVENTORY")

    asset_id = st.text_input("ASSET ID")
    asset_type = st.text_input("ASSET TYPE")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("SEARCH"):
            if asset_id and asset_type:
                st.warning("Enter ONLY Asset ID OR Asset Type.")
            elif not asset_id and not asset_type:
                st.warning("Enter Asset ID or Asset Type.")
            elif asset_id:
                data = fetch(
                    "SELECT * FROM ASSET_INVENTORY WHERE Asset_Id=%s",
                    (asset_id,)
                )
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            elif asset_type:
                data = fetch(
                    "SELECT * FROM ASSET_INVENTORY WHERE Asset_type=%s",
                    (asset_type,)
                )
                st.dataframe(pd.DataFrame(data), use_container_width=True)

    with col2:
        if st.button("ADD"):
            st.session_state.page = "asset_add"
            st.rerun()

    with col3:
        if st.button("UPDATE"):
            st.session_state.page = "asset_update"
            st.rerun()

    with col4:
        if st.button("DELETE"):
            st.session_state.page = "asset_delete"
            st.rerun()

    if st.button("BACK"):
        st.session_state.page = "home"
        st.rerun()

    footer()
# -----------------------------
# ENERGY FORECASTING
# -----------------------------
def energy_forecasting_page():
    header()
    st.markdown("### ENERGY FORECASTING")

    discom_id = st.text_input("DISCOM ID")
    asset_type = st.text_input("ASSET TYPE")

    if st.button("SEARCH"):
        if discom_id and asset_type:
            st.warning("Enter ONLY DISCOM ID OR Asset Type.")
        elif not discom_id and not asset_type:
            st.warning("Enter DISCOM ID or Asset Type.")
        elif discom_id:
            data = fetch("""
                SELECT DF.*
                FROM DYNAMIC_FORECAST DF
                JOIN ASSET_INVENTORY AI
                ON DF.FORECAST_ASSET_ID = AI.Asset_Id
                WHERE AI.DISCOM_Id = %s
            """, (discom_id,))
            st.dataframe(pd.DataFrame(data), use_container_width=True)
        elif asset_type:
            data = fetch("""
                SELECT DF.*
                FROM DYNAMIC_FORECAST DF
                JOIN ASSET_INVENTORY AI
                ON DF.FORECAST_ASSET_ID = AI.Asset_Id
                WHERE AI.Asset_type = %s
            """, (asset_type,))
            st.dataframe(pd.DataFrame(data), use_container_width=True)

    if st.button("BACK"):
        st.session_state.page = "home"
        st.rerun()

    if st.button("PREDICT ENERGY"):
        st.session_state.page = "predicted_energy"
        st.rerun()


    footer()

# -----------------------------
# PREDICTED ENERGY PAGE
# -----------------------------
def predicted_energy_page():
    header()
    st.markdown("## PREDICTED ENERGY")

    asset_id = st.text_input("ASSET ID")

    if st.button("SEARCH"):
        data = fetch("""
            SELECT 
                DF.FORECAST_ASSET_ID AS Asset_ID,
                CONCAT(DF.DYNAMIC_FORECAST_DATE,' ',DF.DYNAMIC_FORECAST_TIME) AS Forecast_Time,
                DF.Forecast_horizon,
                DF.Predicted_generation,
                DF.Predicted_load,
                COALESCE(AI.Description, DEA.Description) AS Prediction_Description
            FROM DYNAMIC_FORECAST DF
            LEFT JOIN AI_INSPECTION_RECORD AI
                ON DF.FORECAST_ASSET_ID = AI.RECORD_ASSET_ID
            LEFT JOIN DECISION_ENGINE_ALERT DEA
                ON DF.FORECAST_ASSET_ID = DEA.Alert_type
            WHERE DF.FORECAST_ASSET_ID = %s
            ORDER BY DF.DYNAMIC_FORECAST_DATE DESC, DF.DYNAMIC_FORECAST_TIME DESC
        """, (asset_id,))

        if not data:
            st.warning("No prediction data found for this Asset ID.")
            return

        df = pd.DataFrame(data)

        # -----------------------------
        # TABLE DISPLAY
        # -----------------------------
        st.dataframe(df, use_container_width=True)

        # -----------------------------
        # VISUALIZATION SECTION
        # -----------------------------
        st.markdown("### 📊 Forecast Visualizations")

        # Prepare data
        df["Forecast_Time"] = pd.to_datetime(df["Forecast_Time"])
        df = df.sort_values("Forecast_Time")

        # -----------------------------
        # GRAPH 1: Generation vs Load
        # -----------------------------
        st.markdown("#### 🔁 Predicted Generation vs Load")

        fig, ax = plt.subplots(figsize=(10, 4))

        ax.plot(
            df["Forecast_Time"],
            df["Predicted_generation"],
            marker="o",
            label="Predicted Generation"
        )

        ax.plot(
            df["Forecast_Time"],
            df["Predicted_load"],
            marker="o",
            label="Predicted Load"
        )

        ax.set_xlabel("Forecast Time")
        ax.set_ylabel("Energy (kW)")
        ax.set_title(
            f"Generation vs Load – {asset_id} ({df['Forecast_horizon'].iloc[0]})"
        )
        ax.legend()
        ax.grid(True)

        st.pyplot(fig)

        # -----------------------------
        # GRAPH 2: Load – Generation Gap
        # -----------------------------
        st.markdown("#### ⚠️ Load–Generation Gap (Decision Insight)")

        df["Load_Gap"] = df["Predicted_load"] - df["Predicted_generation"]

        fig, ax = plt.subplots(figsize=(10, 4))

        ax.bar(
            df["Forecast_Time"],
            df["Load_Gap"],
            color=["red" if x > 0 else "green" for x in df["Load_Gap"]]
        )

        ax.axhline(0, color="black", linewidth=1)
        ax.set_xlabel("Forecast Time")
        ax.set_ylabel("Load – Generation (kW)")
        ax.set_title("Positive Gap → High Load Risk | Negative Gap → Safe")

        st.pyplot(fig)

    if st.button("BACK"):
        st.session_state.page = "energy_forecasting"
        st.rerun()

    footer()



# -----------------------------
# SENSOR MONITORING
# -----------------------------
def sensor_monitoring_page():
    header()
    st.markdown("### SENSOR MONITORING")

    asset_type = st.text_input("ASSET TYPE")

    if st.button("SEARCH"):
        data = fetch("""
            SELECT SD.*
            FROM SENSOR_DATA SD
            JOIN ASSET_INVENTORY AI
            ON SD.ASSET_ID = AI.Asset_Id
            WHERE AI.Asset_type = %s
        """, (asset_type,))
        st.dataframe(pd.DataFrame(data), use_container_width=True)

    if st.button("BACK"):
        st.session_state.page = "home"
        st.rerun()

    footer()

# -----------------------------
# MAINTENANCE MANAGEMENT
# -----------------------------
def maintenance_page():
    header()
    st.markdown("### MAINTENANCE MANAGEMENT")

    asset_id = st.text_input("ASSET ID")

    if st.button("SEARCH"):
        data = fetch("SELECT * FROM MAINTENANCE WHERE ASSET_ID=%s", (asset_id,))
        st.dataframe(pd.DataFrame(data), use_container_width=True)

    if st.button("BACK"):
        st.session_state.page = "home"
        st.rerun()

    footer()

# -----------------------------
# AI INSPECTION RECORD
# -----------------------------
def inspection_page():
    header()
    st.markdown("### AI INSPECTION RECORD")

    asset_id = st.text_input("ASSET ID")

    if st.button("SEARCH"):
        data = fetch(
            "SELECT * FROM AI_INSPECTION_RECORD WHERE RECORD_ASSET_ID=%s",
            (asset_id,)
        )
        st.dataframe(pd.DataFrame(data), use_container_width=True)

    if st.button("BACK"):
        st.session_state.page = "home"
        st.rerun()

    footer()

# -----------------------------
# ROUTER
# -----------------------------
if st.session_state.page == "login":
    login_page()
elif st.session_state.page == "home":
    home_page()
elif st.session_state.page == "asset":
    asset_inventory_page()
elif st.session_state.page == "energy_forecasting":
    energy_forecasting_page()
elif st.session_state.page == "predicted_energy":
    predicted_energy_page()
elif st.session_state.page == "sensor":
    sensor_monitoring_page()
elif st.session_state.page == "maintenance":
    maintenance_page()
elif st.session_state.page == "inspection":
    inspection_page()
elif st.session_state.page == "asset_add":
    asset_add_page()
elif st.session_state.page == "asset_update":
    asset_update_page()
elif st.session_state.page == "asset_delete":
    asset_delete_page()

