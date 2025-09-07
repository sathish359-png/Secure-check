import streamlit as st
import pandas as pd
import pymysql
import plotly.express as px

def create_connection():
    try:
        connection = pymysql.connect(
            host='localhost',
            user= 'root',
            password='0711',
            database='tpolice',
            cursorclass=pymysql.cursors.DictCursor

        )
        return connection
    except Exception as e:
        st.error(f"Database connection Error:{e}")
        return None
    
def fetch_data(query):
    connection = create_connection()
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()
                df = pd.DataFrame(result)
                return df
        finally:
            connection.close()
    else:
        return pd.DataFrame()

st.set_page_config(page_title="SecureCheck Dashboard", layout="wide")
st.title("SecureCheck: Police Check Post Dashboard")

st.header("Police check data sheet")
query = "SELECT * FROM police_stops5"
data = fetch_data(query)
st.dataframe(data,use_container_width=True)

st.sidebar.title("Police Stop Stats")

total_stops = data.shape[0]
st.sidebar.metric("Total police stops", total_stops)

arrests = data[data['stop_outcome'].str.contains("arrest", case=False, na=False)].shape[0]
st.sidebar.metric("Total Arrests", arrests)

warnings = data[data['stop_outcome'].str.contains("warning", case=False, na=False)].shape[0]
st.sidebar.metric("Total Warnings", warnings)

drug_related = data[data['drugs_related_stop'] == 1].shape[0]
st.sidebar.metric("Drug Related Stops", drug_related)

selected_query = st.selectbox("Select a Query to Run", [

    "Total Number of Police Stops",
    "Count of Stops by Violation Type",
    "Number of Arrests vs. Warnings",
    "Average Age of Drivers Stopped",
    "Top 5 Most Frequent Search Types",
    "Count of Stops by Gender",
    "Most Common Violation for Arrests",
    "Top 10 Vehicles Involved in Drug-Related Stops",
    "Most Frequently Searched Vehicles",
    "Driver Age Group with Highest Arrest Rate",
    "Gender Distribution of Drivers Stopped by Country",
    "Race and Gender Combination with Highest Search Rate",
    "Most Traffic Stops by Time of Day",
    "Average Stop Duration by Violation",
    "Night Stops More Likely to Lead to Arrests",
    "Violations Associated with Searches or Arrests",
    "Most Common Violations Among Drivers Under 25",
    "Violations Rarely Resulting in Search or Arrest",
    "Countries with Highest Drug-Related Stop Rate",
    "Arrest Rate by Country and Violation",
    "Country with Most Stops Involving Search",
    "Yearly Breakdown of Stops and Arrests by Country",
    "Driver Violation Trends Based on Age and Race",
    "Time Period Analysis of Stops",
    "Violations with High Search and Arrest Rates",
    "Driver Demographics by Country",
    "Top 5 Violations with Highest Arrest Rates"
])

query_map = {

        "Total Number of Police Stops":
        "SELECT COUNT(*) AS total_stops FROM police_stops5",

    "Count of Stops by Violation Type":
        "SELECT violation, COUNT(*) AS count FROM police_stops5 GROUP BY violation ORDER BY count DESC",

    "Number of Arrests vs. Warnings":
        "SELECT stop_outcome, COUNT(*) AS count FROM police_stops5 GROUP BY stop_outcome",

    "Average Age of Drivers Stopped":
        "SELECT AVG(driver_age) AS average_age FROM police_stops5",

    "Top 5 Most Frequent Search Types":
        "SELECT search_type, COUNT(*) AS count FROM police_stops5 WHERE search_type != '' GROUP BY search_type ORDER BY count DESC LIMIT 5",

    "Count of Stops by Gender":
        "SELECT driver_gender, COUNT(*) AS count FROM police_stops5 GROUP BY driver_gender",

    "Most Common Violation for Arrests":
        "SELECT violation, COUNT(*) AS count FROM police_stops5 WHERE stop_outcome LIKE '%arrest%' GROUP BY violation ORDER BY count DESC LIMIT 1",

     "Top 10 Vehicles Involved in Drug-Related Stops":
        "SELECT vehicle_number, COUNT(*) AS cnt FROM police_stops5 WHERE drugs_related_stop = 1 GROUP BY vehicle_number ORDER BY cnt DESC LIMIT 10",

    "Most Frequently Searched Vehicles":
        "SELECT vehicle_number, COUNT(*) AS cnt FROM police_stops5 WHERE search_conducted = 1 GROUP BY vehicle_number ORDER BY cnt DESC LIMIT 10",

    "Driver Age Group with Highest Arrest Rate":
        "SELECT driver_age, COUNT(*) AS arrests FROM police_stops5 WHERE stop_outcome LIKE '%arrest%' GROUP BY driver_age ORDER BY arrests DESC LIMIT 1",

    "Gender Distribution of Drivers Stopped by Country":
        "SELECT country, driver_gender, COUNT(*) AS count FROM police_stops5 GROUP BY country, driver_gender",

    "Race and Gender Combination with Highest Search Rate":
        "SELECT driver_race, driver_gender, COUNT(*) AS searches FROM police_stops5 WHERE search_conducted = 1 GROUP BY driver_race, driver_gender ORDER BY searches DESC LIMIT 1",

   
    "Most Traffic Stops by Time of Day":
        "SELECT HOUR(stop_time) AS hour, COUNT(*) AS count FROM police_stops5 GROUP BY HOUR(stop_time) ORDER BY count DESC",

    "Average Stop Duration by Violation":
        "SELECT violation, AVG(stop_duration) AS avg_duration FROM police_stops5 GROUP BY violation",

    "Night Stops More Likely to Lead to Arrests":
        "SELECT CASE WHEN HOUR(stop_time) BETWEEN 20 AND 23 OR HOUR(stop_time) BETWEEN 0 AND 5 THEN 'Night' ELSE 'Day' END AS time_period, "
        "SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*) * 100 AS arrest_rate "
        "FROM police_stops5 GROUP BY time_period",

   
    "Violations Associated with Searches or Arrests":
        "SELECT violation, COUNT(*) AS count FROM police_stops5 WHERE search_conducted = 1 OR stop_outcome LIKE '%arrest%' GROUP BY violation ORDER BY count DESC",

    "Most Common Violations Among Drivers Under 25":
        "SELECT violation, COUNT(*) AS count FROM police_stops5 WHERE driver_age < 25 GROUP BY violation ORDER BY count DESC LIMIT 5",

    "Violations Rarely Resulting in Search or Arrest":
        "SELECT violation, COUNT(*) AS total_stops, "
        "SUM(CASE WHEN search_conducted = 1 OR stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS search_or_arrests "
        "FROM police_stops5 GROUP BY violation HAVING search_or_arrests = 0",

    
    "Countries with Highest Drug-Related Stop Rate":
        "SELECT country, COUNT(*) AS drug_stops FROM police_stops5 WHERE drugs_related_stop = 1 GROUP BY country ORDER BY drug_stops DESC",

    "Arrest Rate by Country and Violation":
        "SELECT country, violation, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*) * 100 AS arrest_rate "
        "FROM police_stops5 GROUP BY country, violation",

    "Country with Most Stops Involving Search":
        "SELECT country, COUNT(*) AS searches FROM police_stops5 WHERE search_conducted = 1 GROUP BY country ORDER BY searches DESC LIMIT 1",

 
    "Yearly Breakdown of Stops and Arrests by Country":
        "SELECT YEAR(stop_date) AS year, country, COUNT(*) AS total_stops, "
        "SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS total_arrests "
        "FROM police_stops5 GROUP BY YEAR(stop_date), country",

    "Driver Violation Trends Based on Age and Race":
        "SELECT driver_age, driver_race, violation, COUNT(*) AS count FROM police_stops5 GROUP BY driver_age, driver_race, violation",

    "Time Period Analysis of Stops":
        "SELECT YEAR(stop_date) AS year, MONTH(stop_date) AS month, HOUR(stop_time) AS hour, COUNT(*) AS total_stops "
        "FROM police_stops5 GROUP BY YEAR(stop_date), MONTH(stop_date), HOUR(stop_time)",

    "Violations with High Search and Arrest Rates":
        "SELECT violation, "
        "SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) / COUNT(*) * 100 AS search_rate, "
        "SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*) * 100 AS arrest_rate "
        "FROM police_stops5 GROUP BY violation ORDER BY arrest_rate DESC LIMIT 5",

    "Driver Demographics by Country":
        "SELECT country, driver_age, driver_gender, driver_race, COUNT(*) AS count FROM police_stops5 GROUP BY country, driver_age, driver_gender, driver_race",

    "Top 5 Violations with Highest Arrest Rates":
        "SELECT violation, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*) * 100 AS arrest_rate "
        "FROM police_stops5 GROUP BY violation ORDER BY arrest_rate DESC LIMIT 5"
}


if st.button("Run Query"):
    result = fetch_data(query_map[selected_query])
    if not result.empty:
        st.dataframe(result, use_container_width=True)

        if "count" in result.columns:
            fig = px.bar(result, x=result.columns[0], y="count", title=selected_query)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No results found for the selected query.")

st.header("Add New Police Log & Predict Outcome and Violation")

with st.form("new_log_form"):
    stop_date = st.date_input("Stop Date")
    stop_time = st.time_input("Stop Time")
    country_name = st.text_input("Country Name")
    driver_gender = st.selectbox("Driver Gender", ["Male", "Female"])
    driver_age = st.number_input("Driver Age", min_value=16, max_value=100, value=27)
    driver_race = st.text_input("Driver Race")
    search_conducted = st.selectbox("Was a Search Conducted?", ["0", "1"])
    drug_related_stop = st.selectbox("Was Drug Related?", ["0", "1"])  
    stop_duration = st.selectbox("Stop Duration", data['stop_duration'].dropna().unique())
    vehicle_number = st.text_input("Vehicle Number")
    timestamp = pd.Timestamp.now()

    submitted = st.form_submit_button("Predict Stop Outcome & Violation")

if submitted:
    filtered_data = data[
        (data['driver_gender'] == driver_gender) &
        (data['driver_age'] == driver_age) &
        (data['search_conducted'] == int(search_conducted)) &
        (data['stop_duration'] == stop_duration) &
        (data['drugs_related_stop'] == int(drug_related_stop))
    ]

    if not filtered_data.empty:
        predicted_outcome = filtered_data['stop_outcome'].mode()[0]
        predicted_violation = filtered_data['violation'].mode()[0]
    else:
        predicted_outcome = "Warning"
        predicted_violation = "Speeding"

    search_text = "A search was conducted" if int(search_conducted) else "No search was conducted"
    drug_text = "Was drug-related" if int(drug_related_stop) else "Was not drug-related"

    st.markdown(f"""
    **Predicted Violation:** {predicted_violation}  
    **Predicted Stop Outcome:** {predicted_outcome}  

    A {driver_age}-year-old {driver_gender} driver in {country_name} was stopped at {stop_time.strftime('%I:%M %p')}.  
    {search_text}, and the stop {drug_text}.  

    **Stop Duration:** {stop_duration}  
    **Vehicle Number:** {vehicle_number}  
    """)





















