import mysql.connector
import random
import time
from datetime import datetime

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "hindustan1947",
    "database": "DBMS"
}

SIMULATION_INTERVAL = 10

def generate_id(prefix):
    return f"{prefix}-{int(datetime.now().timestamp() * 1000)}"

print("🚀 Sensor Simulator Started (SOLAR + WIND | AUTO MODE)")

while True:
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
        SELECT Asset_Id, Asset_type, Operation_status
        FROM ASSET_INVENTORY
        WHERE Asset_type IN ('SOLAR','WIND')
        AND Operation_status IN ('ACTIVE','MAINTENANCE')
        """)
        assets = cursor.fetchall()

        if not assets:
            time.sleep(SIMULATION_INTERVAL)
            continue

        cursor.execute("""
        SELECT Sensor_Id
        FROM SENSOR_DATA
        ORDER BY CAST(SUBSTRING(Sensor_Id, 5) AS UNSIGNED) DESC
        LIMIT 1
        """)
        row = cursor.fetchone()
        sensor_num = int(row["Sensor_Id"].split("-")[1]) + 1 if row else 1001

        for asset in assets:
            asset_id = asset["Asset_Id"]
            asset_type = asset["Asset_type"]
            asset_status = asset["Operation_status"]

            if random.random() < 0.1:
                asset_status = "MAINTENANCE" if asset_status == "ACTIVE" else "ACTIVE"
                cursor.execute("""
                UPDATE ASSET_INVENTORY
                SET Operation_status = %s
                WHERE Asset_Id = %s
                """, (asset_status, asset_id))

            sensor_status = "NORMAL" if asset_status == "ACTIVE" else "MAINTENANCE"

            if asset_type == "SOLAR":
                power = random.uniform(300, 500)
                voltage = random.uniform(390, 420)
                temperature = random.uniform(25, 70)
            else:
                power = random.uniform(200, 450)
                voltage = random.uniform(380, 415)
                temperature = random.uniform(20, 65)

            current = random.uniform(10, 30)
            humidity = random.uniform(30, 90)

            sensor_id = f"SNS-{sensor_num}"
            sensor_num += 1
            timestamp = datetime.now()

            cursor.execute("""
            INSERT INTO SENSOR_DATA
            (Sensor_Id, Asset_Id, Power_output, Operation_status,
             Voltage, Current, Temperature, Humidity, SENSOR_DATA_TIMESTAMP)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                sensor_id,
                asset_id,
                round(power, 2),
                sensor_status,
                round(voltage, 2),
                round(current, 2),
                round(temperature, 2),
                round(humidity, 2),
                timestamp
            ))

            issue_detected = False
            defect_type = ""
            confidence = 0.0
            description = ""

            if temperature > 55:
                issue_detected = True
                defect_type = "Overheating"
                confidence = round(random.uniform(0.90, 0.99), 2)
                description = f"Temperature reached {temperature:.2f}°C"

            elif voltage < 385 or voltage > 418:
                issue_detected = True
                defect_type = "Voltage Anomaly"
                confidence = round(random.uniform(0.85, 0.95), 2)
                description = f"Voltage abnormal: {voltage:.2f}V"

            elif humidity > 80:
                issue_detected = True
                defect_type = "Moisture Risk"
                confidence = round(random.uniform(0.75, 0.90), 2)
                description = f"Humidity too high: {humidity:.2f}%"

            if issue_detected:
                record_id = generate_id("REC")
                cursor.execute("""
                INSERT INTO AI_INSPECTION_RECORD
                (Record_Id, Defect_type, Confidence_score,
                 Inspect_date, Description, RECORD_ASSET_ID)
                VALUES (%s,%s,%s,%s,%s,%s)
                """, (
                    record_id,
                    defect_type,
                    confidence,
                    timestamp.date(),
                    description,
                    asset_id
                ))

            if issue_detected and confidence >= 0.9:
                event_id = generate_id("MNT")
                cursor.execute("""
                INSERT INTO MAINTENANCE
                (Event_Id, Fault_type, Date_schedule, Cost,
                 Priority, Completion_date, Maintenance_type,
                 Description, ASSET_ID)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    event_id,
                    defect_type,
                    timestamp.date(),
                    random.randint(5000, 30000),
                    "HIGH",
                    None,
                    "CORRECTIVE",
                    f"Auto-generated from sensor anomaly: {description}",
                    asset_id
                ))

        conn.commit()
        cursor.close()
        conn.close()

        print(f"✅ Cycle completed at {datetime.now().strftime('%H:%M:%S')}")
        time.sleep(SIMULATION_INTERVAL)

    except Exception as e:
        print("❌ Simulator error:", e)
        time.sleep(5)
