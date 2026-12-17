
import streamlit as st
import pandas as pd

# ---------------------------------
# FLOOD RESILIENCE AI
# Initial MVP - Version 1.0
# ---------------------------------

st.set_page_config(
    page_title="FloodResilience AI",
    page_icon="🌊",
    layout="wide"
)

# ---------------------------------
# APPLICATION TITLE
# ---------------------------------

st.title("🌊 FloodResilience AI")
st.subheader(
    "AI-Powered Flood Resilience and Community Support System"
)

st.caption(
    "Supporting community vulnerability assessment "
    "and disaster resilience planning in Khyber Pakhtunkhwa, Pakistan."
)

# ---------------------------------
# KP DISTRICTS
# ---------------------------------

districts = [
    "Swat", "Peshawar", "Nowshera", "Charsadda",
    "Mardan", "Kohat", "Bannu", "D.I. Khan",
    "Dir Lower", "Dir Upper", "Chitral Lower",
    "Chitral Upper", "Mansehra", "Abbottabad",
    "Battagram", "Buner", "Shangla", "Karak",
    "Lakki Marwat", "Tank", "Kurram", "Orakzai",
    "Khyber", "Mohmand", "Bajaur",
    "North Waziristan", "South Waziristan Upper",
    "South Waziristan Lower", "Hangu", "Haripur",
    "Swabi", "Torghar", "Kohistan Upper",
    "Kohistan Lower", "Kolai-Palas"
]

# ---------------------------------
# SAMPLE COMMUNITY DATA
# ---------------------------------

sample_data = pd.DataFrame([
    {
        "District": "Swat",
        "Community": "Sample Village A",
        "Households": 250,
        "Affected": 120,
        "Damaged": 80,
        "Vulnerable": 65,
        "Food": 90,
        "Water": 110,
        "Shelter": 65
    },
    {
        "District": "Nowshera",
        "Community": "Sample Village B",
        "Households": 300,
        "Affected": 180,
        "Damaged": 100,
        "Vulnerable": 95,
        "Food": 140,
        "Water": 150,
        "Shelter": 100
    },
    {
        "District": "Chitral Lower",
        "Community": "Sample Village C",
        "Households": 180,
        "Affected": 75,
        "Damaged": 35,
        "Vulnerable": 40,
        "Food": 55,
        "Water": 60,
        "Shelter": 30
    }
])

# ---------------------------------
# SIDEBAR
# ---------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Community Assessment",
        "Vulnerability Analysis",
        "Needs Assessment",
        "About Project"
    ]
)

st.sidebar.divider()

district = st.sidebar.selectbox(
    "Select KP District",
    ["All Districts"] + districts
)

# ---------------------------------
# FILTER DATA
# ---------------------------------

if district == "All Districts":
    filtered = sample_data.copy()
else:
    filtered = sample_data[
        sample_data["District"] == district
    ].copy()

# ---------------------------------
# VULNERABILITY SCORING
# ---------------------------------

def calculate_score(row):
    households = max(row["Households"], 1)

    exposure = (
        row["Affected"] / households
    ) * 100

    social = (
        row["Vulnerable"] / households
    ) * 100

    service_needs = (
        (
            row["Food"] +
            row["Water"] +
            row["Shelter"]
        ) / (3 * households)
    ) * 100

    score = (
        exposure * 0.30 +
        social * 0.40 +
        service_needs * 0.30
    )

    return round(min(score, 100), 2)


def vulnerability_level(score):
    if score >= 75:
        return "Very High"
    elif score >= 50:
        return "High"
    elif score >= 25:
        return "Moderate"
    return "Low"


if not filtered.empty:
    filtered["Vulnerability Score"] = filtered.apply(
        calculate_score, axis=1
    )

    filtered["Risk Level"] = filtered[
        "Vulnerability Score"
    ].apply(vulnerability_level)

# ---------------------------------
# DASHBOARD
# ---------------------------------

if page == "Dashboard":

    st.header("📊 Community Resilience Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Communities",
        len(filtered)
    )

    col2.metric(
        "Affected Households",
        int(filtered["Affected"].sum())
    )

    col3.metric(
        "Damaged Houses",
        int(filtered["Damaged"].sum())
    )

    high_risk = (
        filtered["Risk Level"].isin(
            ["High", "Very High"]
        ).sum()
    )

    col4.metric(
        "High-Risk Communities",
        int(high_risk)
    )

    st.divider()

    st.subheader("Community Vulnerability Overview")

    if not filtered.empty:
        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Vulnerability Scores")

        chart_data = filtered.set_index(
            "Community"
        )["Vulnerability Score"]

        st.bar_chart(chart_data)
    else:
        st.info(
            "No sample records for this district. "
            "Add an assessment to begin."
        )

    st.caption(
        "Demonstration data only. Figures are simulated, "
        "not verified field observations."
    )

# ---------------------------------
# COMMUNITY ASSESSMENT
# ---------------------------------

elif page == "Community Assessment":

    st.header("📝 Community Assessment Form")

    with st.form("community_form"):

        selected_district = st.selectbox(
            "District",
            districts
        )

        community = st.text_input(
            "Village / Community Name"
        )

        households = st.number_input(
            "Total Households",
            min_value=1,
            value=100
        )

        affected = st.number_input(
            "Affected Households",
            min_value=0,
            max_value=int(households),
            value=30
        )

        damaged = st.number_input(
            "Damaged Houses",
            min_value=0,
            max_value=int(households),
            value=15
        )

        vulnerable = st.number_input(
            "Vulnerable Households",
            min_value=0,
            max_value=int(households),
            value=20
        )

        st.subheader("Community Needs")

        food = st.number_input(
            "Households needing food",
            min_value=0,
            max_value=int(households),
            value=20
        )

        water = st.number_input(
            "Households needing clean water",
            min_value=0,
            max_value=int(households),
            value=25
        )

        shelter = st.number_input(
            "Households needing shelter",
            min_value=0,
            max_value=int(households),
            value=15
        )

        submitted = st.form_submit_button(
            "Submit Community Assessment"
        )

    if submitted:

        if not community.strip():
            st.error("Please enter a community name.")

        elif (
            affected > households or
            damaged > households or
            vulnerable > households or
            food > households or
            water > households or
            shelter > households
        ):
            st.error(
                "Household counts cannot exceed total households."
            )

        else:

            new_record = pd.DataFrame([{
                "District": selected_district,
                "Community": community,
                "Households": households,
                "Affected": affected,
                "Damaged": damaged,
                "Vulnerable": vulnerable,
                "Food": food,
                "Water": water,
                "Shelter": shelter
            }])

            if "assessments" not in st.session_state:
                st.session_state.assessments = []

            st.session_state.assessments.append(
                new_record.to_dict("records")[0]
            )

            st.success(
                "Community assessment submitted successfully!"
            )

            st.info(
                "This initial version stores new records "
                "in the current application session only."
            )

# ---------------------------------
# VULNERABILITY ANALYSIS
# ---------------------------------

elif page == "Vulnerability Analysis":

    st.header("🔍 Community Vulnerability Analysis")

    if not filtered.empty:

        for _, row in filtered.iterrows():

            st.subheader(row["Community"])

            st.metric(
                "Vulnerability Score",
                f'{row["Vulnerability Score"]}/100'
            )

            st.write(
                "Risk Level:",
                row["Risk Level"]
            )

            st.progress(
                int(row["Vulnerability Score"])
            )

            st.divider()

    else:
        st.info("No sample records available.")

# ---------------------------------
# NEEDS ASSESSMENT
# ---------------------------------

elif page == "Needs Assessment":

    st.header("🚑 Community Needs Assessment")

    if not filtered.empty:

        needs = pd.DataFrame({
            "Need": [
                "Food",
                "Clean Water",
                "Shelter"
            ],
            "Households": [
                filtered["Food"].sum(),
                filtered["Water"].sum(),
                filtered["Shelter"].sum()
            ]
        })

        st.dataframe(
            needs,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            needs.set_index("Need")
        )

        st.warning(
            "These are preliminary needs estimates "
            "based on demonstration or submitted data."
        )

    else:
        st.info("No sample records available.")

# ---------------------------------
# ABOUT PROJECT
# ---------------------------------

elif page == "About Project":

    st.header("About FloodResilience AI")

    st.write("""
    FloodResilience AI is an AI-powered community
    assessment and disaster resilience support platform.

    The project focuses on Khyber Pakhtunkhwa, Pakistan.

    Its objectives are:

    - Assess community vulnerability.
    - Identify flood-related needs.
    - Support relief prioritization.
    - Generate resilience recommendations.
    - Strengthen evidence-based disaster planning.
    """)

    st.info(
        "This is an initial MVP. It is a decision-support "
        "prototype, not an operational flood warning system."
    )

st.divider()

st.caption(
    "FloodResilience AI | HEC-ASPIRE Cohort 12 Hackathon | 2026"
)
