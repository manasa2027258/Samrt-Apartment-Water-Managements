import sqlite3
from database import save_survey,create_database
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import IsolationForest
from datetime import datetime

st.set_page_config(
    page_title="Smart Apartment Water Management",
    page_icon="💧",
    layout="wide"
)
create_database()
# LOAD APARTMENT DATASET

try:
    df = pd.read_csv("apartment_water_dataset.csv")
    
    

except FileNotFoundError:
    st.error("Dataset file not found. Please check the CSV filename.")
# ---------------- PAGE DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #07152f;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #102448;
}
h1, h2, h3, p, label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #142c53;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #2876bd;
}
div[data-testid="stMetricValue"] {
    color: #42c8ff;
}
.stButton button {
    background-color: #087eaa;
    color: white;
    border-radius: 8px;
}
.stTextInput input,
.stTextArea textarea {
    color: black !important;
    background-color: white !important;
    caret-color: black !important;
}
.stAlert p {
    color: #14532d !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SAMPLE DATA ----------------

blocks = ["A", "B", "C", "D"]

data = df.groupby("Block", as_index=False).agg({
    "Water_Flow_LPM": "mean",
    "Pressure_Bar": "mean"
})

data = data.rename(columns={
    "Water_Flow_LPM": "Water Flow",
    "Pressure_Bar": "Pressure"
})



# ---------------- AI MODEL ----------------

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

X = df[["Water_Flow_LPM", "Pressure_Bar"]]
y = df["Leakage_Status"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

df["AI_Prediction"] = model.predict(X)


block_ai = (
    df.groupby("Block")["AI_Prediction"]
    .apply(
        lambda x: "Suspected Leak"
        if (x == "Leak").mean() >= 0.15
        else "Normal"
    )
    .reset_index(name="Status")
)
data = data.merge(block_ai, on="Block", how="left")

data["AI Result"] = data["Status"].apply(
    lambda x: -1 if x == "Suspected Leak" else 1
)
# ---------------- SEVERITY LEVELS ----------------

NORMAL_PRESSURE = 4.0

def calculate_severity(row):

    if row["Status"] != "Suspected Leak":
        return "Normal"

    pressure_drop = (
        (NORMAL_PRESSURE - row["Pressure"]) / NORMAL_PRESSURE
    ) * 100

    if pressure_drop < 10:
        return "Low"

    elif pressure_drop <= 25:
        return "Medium"

    else:
        return "High"


data["Severity"] = data.apply(calculate_severity, axis=1)

# ---------------- SIDEBAR MENU ----------------

st.sidebar.title("💧 SMART WATER")

if "manager_logged_in" not in st.session_state:
    st.session_state["manager_logged_in"] = False

if st.session_state["manager_logged_in"]:
    menu_options = [
        "Dashboard",
        "Leak Survey",
        "AI-Based Analysis",
        "Reports",
        "Settings",
        "Manager Login"
    ]
else:
    menu_options = [
        "Dashboard",
        "Leak Survey",
        "AI-Based Analysis",
        "Manager Login"
    ]

page = st.sidebar.radio("MAIN MENU", menu_options)

st.sidebar.markdown("---")
st.sidebar.success("● Software Prototype Active")
st.sidebar.write("Save Water, Build a Sustainable Community 💙")
# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🏢 Smart Apartment Water Management")
    st.caption("AI-Based Leak Detection System | Monitor • Detect • Conserve")

    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Water Supply", "25,400 L")
    col2.metric("Suspected Leaks", str((data["AI Result"] == -1).sum()))
    col3.metric("Average Pressure", "3.8 bar")
    col4.metric("Estimated Water Loss", "1,250 L")

    st.markdown("---")

    left, middle, right = st.columns([1.5, 1.2, 1.1])

    with left:
        st.subheader("📊 Water Flow Monitoring")

        chart_data = pd.DataFrame({
            "Time": ["10 AM", "11 AM", "12 PM", "1 PM"],
            "Block A": [880, 900, 895, 880],
            "Block B": [750, 800, 500, 500],
            "Block C": [780, 820, 850, 830],
            "Block D": [650, 680, 650, 650]
        })

        chart_data = chart_data.melt(
            id_vars="Time",
            var_name="Apartment Block",
            value_name="Water Flow"
        )

        fig = px.line(
            chart_data,
            x="Time",
            y="Water Flow",
            color="Apartment Block",
            markers=True,
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="#102448",
            plot_bgcolor="#102448",
            font_color="white",
            margin=dict(l=10, r=10, t=20, b=10)
        )
        st.plotly_chart(fig, use_container_width=True)

    with middle:
        st.subheader("🏢 Apartment Block Status")

        display_data = data[
            ["Block", "Water Flow", "Pressure", "Status"]
        ].copy()

        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

    with right:
        st.subheader("🧠 AI Analysis Result")

        leaks = data[data["AI Result"] == -1]

        if len(leaks) > 0:
            st.error("⚠️ Anomaly Detected")

            for _, row in leaks.iterrows():
                st.write(f"🔴 Block {row['Block']}: Unusual readings")
                st.write(f"Pressure: {row['Pressure']} bar")

            st.warning("Possible water leakage. Please inspect.")
        else:
            st.success("All Blocks Normal")

    st.markdown("---")

    survey_col, alert_col, repair_col = st.columns(3)

    with survey_col:
        st.subheader("📋 Automatic Leak Survey")
        if len(leaks) > 0:
            for _, row in leaks.iterrows():
                st.write("Leak ID: L00" + str(row["Block"]))
                st.write("Apartment: Block " + row["Block"])
                st.write("Pipeline: P-10" + str(row["Block"]))
                st.write("Pressure:", row["Pressure"], "bar")
                st.write("Severity: High",row["Severity"])
                st.write("Status: Pending Inspection")
        else:
            st.write("No suspected leaks.")

    
    
    with alert_col:
        st.subheader("🔔 Live Alert Notification")

        manual_alerts = pd.DataFrame()

        try:
            conn = sqlite3.connect("water_management.db")

            manual_alerts = pd.read_sql_query(
                "SELECT * FROM survey_records",
                conn
            )

            conn.close()

        except Exception as e:
            st.warning(f"Could not load complaints: {e}")

        if len(leaks) > 0 or not manual_alerts.empty:

            st.error("🚨 WATER LEAKAGE ALERT!")

            if len(leaks) > 0:
                st.write("AI detected possible leakage.")

            if not manual_alerts.empty:
                st.write("New Manual Survey Complaints:")

                for _, complaint in manual_alerts.iterrows():
                    st.error(
                        f"Block: {complaint['block']}"
                    )
                    st.write(
                        f"Pipeline: {complaint['pipeline_id']}"
                    )
                    st.write(
                        f"Problem: {complaint['issue']}"
                    )
                    st.write(
                        f"Description: {complaint['description']}"
                    )    

        else:
            st.success("No active leakage alerts.")    
    with repair_col:
        st.subheader("🛠️ After Repair")
        st.write("Illustrative repair comparison")
        st.write("Before Repair: 2.0 bar")
        st.write("After Repair: 4.0 bar")
        st.success("Example: Water system restored")
# ---------------- LEAK SURVEY ----------------

elif page == "Leak Survey":

    st.title("📋 Pipeline Leakage Survey")

    st.write(
        "Enter available pipeline information. "
        "Pipeline ID, description and photo are optional."
    )

    # Required field
    location = st.selectbox(
        "Apartment Block",
        ["A", "B", "C", "D"]
    )

    # Optional Pipeline ID
    pipeline = st.text_input(
        "Pipeline ID (Optional)",
        placeholder="Enter Pipeline ID if available"
    )

    # Optional problem selection
    problem = st.selectbox(
        "Select Problem (Optional)",
        [
            "Not Specified",
            "Water Leakage",
            "High Water Flow",
            "Low Water Flow",
            "Low Water Pressure",
            "Pipe Damage",
            "Other"
        ]
    )

    # Optional description
    additional_details = st.text_area(
        "Problem Description (Optional)",
        placeholder="Describe the problem if available..."
    )

    # Optional photo
    photo = st.camera_input(
        "Pipeline Photo (Optional)"
    )

    st.markdown("---")

    if st.button("💾 Save Survey", type="primary"):

        try:
            survey_date = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            # Photo is optional
            photo_bytes = (
                photo.getvalue()
                if photo is not None
                else None
            )

            # Empty fields are allowed
            save_survey(
                block=location,
                issue=problem,
                description=additional_details.strip() or None,
                date=survey_date,
                photo=photo_bytes,
                pipeline_id=pipeline.strip() or None
           
            )

            st.success(
                "✅ Survey submitted successfully!"
            )

            st.balloons()

        except Exception as e:

            st.error(
                f"Unable to save survey: {e}"
            )
# ---------------- AI-BASED ANALYSIS ----------------

elif page == "AI-Based Analysis":

   st.title("AI-Based Water Leakage Analysis")  

   st.write(  
       "Analyze apartment water readings "  
       "and manual leak survey records."  
   )  

   st.subheader("Automatic Water Analysis")  

   selected_block = st.selectbox(  
      "Select Apartment Block",  
       ["A", "B", "C", "D"]  
   )  

   block_data = df[df["Block"] == selected_block]  

   if not block_data.empty:  

      avg_flow = block_data["Water_Flow_LPM"].mean()  
      avg_pressure = block_data["Pressure_Bar"].mean()  

      prediction = model.predict(  
          [[avg_flow, avg_pressure]]  
      )[0]  

      st.metric("Average Water Flow", round(avg_flow, 2))  
      st.metric("Average Pressure", round(avg_pressure, 2))  

      st.subheader("AI Prediction")  

      if prediction == "Leak":  
          st.error("AI Result: Potential Leakage")  
      else:  
          st.success("AI Result: No Leakage Predicted")  

   st.divider()  

   st.subheader("Manual Leak Survey Analysis")  

   conn = sqlite3.connect("water_management.db")  

   survey_data = pd.read_sql_query(  
       "SELECT * FROM survey_records", conn  
   )  

   conn.close()  

   if not survey_data.empty:  

      st.write("Total Manual Surveys:", len(survey_data))  

      st.dataframe(survey_data, use_container_width=True)  

   else:  
       st.info("No manual survey records available.")  

   st.info(  
       "AI prediction is based on simulated training data. "  
       "It is an indication, not confirmation of a real leak."  
   )


    
# ---------------- REPORTS ----------------

elif page == "Reports":

    st.title("📊 Water Management Reports")

    # 1. Water Flow Report
    st.subheader("1. Block-wise Water Flow")
    st.bar_chart(data.set_index("Block")["Water Flow"])

    # 2. Pressure Report
    st.subheader("2. Block-wise Water Pressure")
    st.bar_chart(data.set_index("Block")["Pressure"])

    # 3. Automatic Monitoring Report
    st.subheader("3. Automatic Monitoring Report")

    st.dataframe(
        df[[
            "Date_Time",
            "Block",
            "Water_Flow_LPM",
            "Pressure_Bar",
            "Leakage_Status",
            "AI_Prediction"
        ]],
        use_container_width=True
    )

    # Download Automatic Report
    automatic_csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Automatic Water Report",
        automatic_csv,
        "automatic_water_report.csv",
        "text/csv"
    )

    # 4. Manual Leak Survey Report
    st.subheader("4. Manual Leak Survey Report")

    try:
        conn = sqlite3.connect("water_management.db")

        survey_data = pd.read_sql_query(
            "SELECT * FROM survey_records",
            conn
        )

        conn.close()

        if not survey_data.empty:
            st.dataframe(
                survey_data,
                use_container_width=True
            )

            survey_csv = survey_data.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Leak Survey Report",
                survey_csv,
                "leak_survey_report.csv",
                "text/csv"
            )
        else:
            st.info("No manual survey records available yet.")

    except Exception as e:
        st.error(f"Survey report error: {e}")

    # 5. Report Summary
    st.subheader("5. Report Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Automatic Readings",
            len(df)
        )

    with col2:
        st.metric(
            "Total Manual Surveys",
            len(survey_data) if "survey_data" in locals() else 0
        )

    # 6. Manual Survey Analysis
    st.subheader("6. Manual Survey Analysis")

    if "survey_data" in locals() and not survey_data.empty:

        st.write("Block-wise Leak Surveys")
        st.bar_chart(survey_data["block"].value_counts())

        st.write("Pipeline-wise Survey Records")
        st.bar_chart(survey_data["issue"].value_counts())

        leak_count = survey_data["description"].astype(str).str.contains(
            "leak", case=False
        ).sum()

        st.metric("Total Manual Leak Alerts", int(leak_count))

        st.write("Complete Manual Survey Records")
        st.dataframe(survey_data, use_container_width=True)

    else:
        st.info("No manual survey records available.")
    
        
# ---------------- SETTINGS ----------------

elif page == "Settings":

    st.title("⚙️ System Settings")

    st.write("Project: Smart Apartment Water Management")
    st.write("AI Model: Random Forest")
    st.write("Dashboard: Streamlit")
    st.write("Graph Library: Plotly")
    st.write("Data Storage: CSV")

    st.info("This prototype uses simulated water readings. Actual sensors are not connected.")
# ---------------- MANAGER LOGIN ----------------

elif page == "Manager Login":

    st.title("Manager Login")

    if st.session_state.manager_logged_in:
        st.success("Manager already logged in!")

        if st.button("Logout"):
            st.session_state.manager_logged_in = False
            st.rerun()

    else:
        username = st.text_input("Manager Username")
        password = st.text_input(
            "Manager Password",
            type="password"
        )

        if st.button("Login"):
            if (
                username == st.secrets["manager"]["username"]
                and password == st.secrets["manager"]["password"]
            ):
                st.session_state.manager_logged_in = True
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid Username or Password")
