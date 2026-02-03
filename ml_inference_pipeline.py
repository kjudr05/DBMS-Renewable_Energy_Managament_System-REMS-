import mysql.connector
import pandas as pd
import numpy as np
import pickle
from tensorflow.keras.models import load_model

class RLAgent:
    def __init__(self):
        self.q_table = {}

    def get_q(self, state):
        return self.q_table.get(tuple(state), [0, 0, 0])

    def choose_action(self, state):
        return int(np.argmax(self.get_q(state)))

print("Loading ML models...")

lstm_model = load_model("ml_models/lstm_model.keras")

with open("ml_models/scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("ml_models/rl_agent.pkl", "rb") as f:
    agent = pickle.load(f)

print("Models loaded")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="hindustan1947",
    database="DBMS"
)
cursor = conn.cursor(dictionary=True)

cursor.execute("""
SELECT Asset_Id
FROM ASSET_INVENTORY
WHERE Operation_status = 'ACTIVE'
""")
assets = cursor.fetchall()

for asset in assets:
    asset_id = asset["Asset_Id"]

    sensor_df = pd.read_sql(f"""
    SELECT Power_output, Voltage, Current, Temperature, Humidity
    FROM SENSOR_DATA
    WHERE Asset_Id = '{asset_id}'
    ORDER BY SENSOR_DATA_TIMESTAMP DESC
    LIMIT 24
    """, conn)

    if len(sensor_df) < 24:
        continue

    features = scaler.transform(sensor_df.values[::-1]).reshape(1, 24, 5)
    pred_scaled = lstm_model.predict(features)

    power_min, power_max = scaler.data_min_[0], scaler.data_max_[0]
    pred_generation = pred_scaled[0][0] * (power_max - power_min) + power_min
    pred_load = pred_generation + np.random.normal(50, 15)

    action = agent.choose_action(np.array([pred_load, pred_generation]))

    ACTIONS = {
        0: ("Low DISCOM Usage", "Maximize Renewable Utilization"),
        1: ("High Load Risk", "Increase DISCOM Supply"),
        2: ("Stable", "No Action Required")
    }

    alert_type, recommended_action = ACTIONS[action]

    if alert_type == "High Load Risk":
        description = (
            "Forecast analysis indicates that the expected demand may exceed "
            "the current generation capacity. Preventive maintenance is "
            "recommended to avoid possible overload."
        )
        new_status = "MAINTENANCE"

    elif alert_type == "Low DISCOM Usage":
        description = (
            "The asset is projected to operate efficiently with sufficient "
            "renewable generation, minimizing dependency on external grid supply."
        )
        new_status = "INACTIVE"

    else:
        description = (
            "Operational parameters indicate a stable balance between energy "
            "generation and consumption. No immediate action is required."
        )
        new_status = "ACTIVE"

    cursor.execute("""
    UPDATE ASSET_INVENTORY
    SET Operation_status = %s
    WHERE Asset_Id = %s
    """, (new_status, asset_id))

    cursor.execute("""
    SELECT Forecast_id FROM DYNAMIC_FORECAST
    ORDER BY CAST(SUBSTRING(Forecast_id, 4) AS UNSIGNED) DESC LIMIT 1
    """)
    row = cursor.fetchone()
    f_id = f"DF-{int(row['Forecast_id'].split('-')[1])+1 if row else 1001}"

    cursor.execute("""
    INSERT INTO DYNAMIC_FORECAST
    VALUES (%s, '24 HOURS', %s, %s, CURDATE(), CURTIME(), %s)
    """, (f_id, float(pred_load), float(pred_generation), asset_id))

    cursor.execute("""
    SELECT Alert_Id FROM DECISION_ENGINE_ALERT
    ORDER BY CAST(SUBSTRING(Alert_Id, 5) AS UNSIGNED) DESC LIMIT 1
    """)
    row = cursor.fetchone()
    a_id = f"ALT-{int(row['Alert_Id'].split('-')[1])+1 if row else 2001}"

    cursor.execute("""
    INSERT INTO DECISION_ENGINE_ALERT
    VALUES (%s, %s, CURTIME(), %s, 'PENDING', %s)
    """, (a_id, alert_type, description, recommended_action))

    cursor.execute("""
    SELECT Record_Id FROM AI_INSPECTION_RECORD
    ORDER BY CAST(SUBSTRING(Record_Id, 5) AS UNSIGNED) DESC LIMIT 1
    """)
    row = cursor.fetchone()
    r_id = f"REC-{int(row['Record_Id'].split('-')[1])+1 if row else 5001}"

    confidence = 0.9 if alert_type == "High Load Risk" else 0.85

    cursor.execute("""
    INSERT INTO AI_INSPECTION_RECORD
    VALUES (%s, %s, %s, CURDATE(), %s, %s)
    """, (r_id, alert_type, confidence, description, asset_id))

    if alert_type == "High Load Risk":
        cursor.execute("""
        SELECT Event_Id FROM MAINTENANCE
        ORDER BY CAST(SUBSTRING(Event_Id, 5) AS UNSIGNED) DESC LIMIT 1
        """)
        row = cursor.fetchone()
        m_id = f"MNT-{int(row['Event_Id'].split('-')[1])+1 if row else 8001}"

        cursor.execute("""
        INSERT INTO MAINTENANCE
        VALUES (%s, 'Overload Risk', CURDATE(), 20000,
                'High', 'Preventive', %s,
                'Scheduled automatically based on ML forecast')
        """, (m_id, asset_id))

conn.commit()
cursor.close()
conn.close()

print("✅ ML inference completed for all assets")
