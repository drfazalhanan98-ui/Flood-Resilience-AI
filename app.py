
import streamlit as st
import pandas as pd
from pathlib import Path
from groq import Groq

# ---------------------------------
# FLOOD RESILIENCE AI - MVP 1.1
# ---------------------------------

st.set_page_config(
    page_title="FloodResilience AI",
    page_icon="🌊",
    layout="wide"
)

DATA_FILE = Path("data/sample_communities.csv")

st.title("🌊 FloodResilience AI")
st.subheader(
    "AI-Powered Flood Resilience and Community Support System"
)
st.caption(
    "Community vulnerability assessment and disaster resilience "
    "planning in Khyber Pakhtunkhwa, Pakistan."
)

# ---------------------------------
# DISTRICTS
# ---------------------------------

districts = [
    "Swat", "Peshawar", "Nowshera", "Charsadda",
    "Mardan", "Kohat", "Bannu", "D.I. Khan",
    "Dir Lower", "Dir Upper", "Lower Chitral",
    "Upper Chitral", "Mansehra", "Abbottabad",
    "Battagram", "Buner", "Shangla", "Karak",
    "Lakki Marwat", "Tank", "Kurram", "Orakzai",
    "Khyber", "Mohmand", "Bajaur",
    "North Waziristan", "South Waziristan Upper",
    "South Waziristan Lower", "Hangu", "Haripur",
    "Swabi", "Torghar", "Upper Kohistan",
    "Lower Kohistan", "Kolai-Palas"
]

# ---------------------------------
# LOAD CSV DATA
# ---------------------------------

required_columns = [
    "community", "district", "households", "population",
    "flood_exposure", "housing_damage",
    "social_vulnerability", "essential_services_need",
    "livelihood_loss"
]

try:
    sample_data = pd.read_csv(DATA_FILE)

    missing = [
        col for col in required_columns
        if col not in sample_data.columns
    ]

    if missing:
        st.error(f"CSV is missing columns: {missing}")
        st.stop()

    # Standardize column names for the application
    sample_data = sample_data.rename(columns={
        "community": "Community",
        "district": "District",
        "households": "Households",
        "population": "Population",
        "flood_exposure": "Flood Exposure",
        "housing_damage": "Housing Damage",
        "social_vulnerability": "Social Vulnerability",
        "essential_services_need": "Essential Services Need",
        "livelihood_loss": "Livelihood Loss"
    })

    sample_data["Data Source"] = "Simulated Sample"

except FileNotFoundError:
    st.error(
        "Sample dataset not found. Please check "
        "data/sample_communities.csv in your GitHub repository."
    )
    st.stop()

# ---------------------------------
# SESSION STORAGE
# ---------------------------------

if "assessments" not in st.session_state:
    st.session_state.assessments = []

manual_data = pd.DataFrame(st.session_state.assessments)

if not manual_data.empty:
    all_data = pd.concat(
        [sample_data, manual_data],
        ignore_index=True
    )
else:
    all_data = sample_data.copy()

# ---------------------------------
# VULNERABILITY SCORING
# ---------------------------------

def calculate_score(row):
    score = (
        row["Flood Exposure"] * 0.30
        + row["Social Vulnerability"] * 0.40
        + row["Essential Services Need"] * 0.30
    )

    return round(max(0, min(score, 100)), 2)


def vulnerability_level(score):
    if score >= 75:
        return "Very High"
    elif score >= 50:
        return "High"
    elif score >= 25:
        return "Moderate"
    return "Low"


all_data["Vulnerability Score"] = all_data.apply(
    calculate_score, axis=1
)

all_data["Risk Level"] = all_data[
    "Vulnerability Score"
].apply(vulnerability_level)

# Estimated counts derived from reported percentages
all_data["Estimated Affected Households"] = (
    all_data["Households"] * all_data["Flood Exposure"] / 100
).round().astype(int)

all_data["Estimated Damaged Houses"] = (
    all_data["Households"] * all_data["Housing Damage"] / 100
).round().astype(int)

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
        "AI Resilience Advisor",
        "About Project"
    ]
)

st.sidebar.divider()

available_districts = sorted(
    set(districts + all_data["District"].dropna().tolist())
)

district = st.sidebar.selectbox(
    "Select KP District",
    ["All Districts"] + available_districts
)

# ---------------------------------
# FILTER DATA
# ---------------------------------

if district == "All Districts":
    filtered = all_data.copy()
else:
    filtered = all_data[
        all_data["District"] == district
    ].copy()

# ---------------------------------
# DASHBOARD
# ---------------------------------

if page == "Dashboard":

    st.header("📊 Community Resilience Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Communities", len(filtered))

    col2.metric(
        "Estimated Affected Households",
        int(filtered["Estimated Affected Households"].sum())
    )

    col3.metric(
        "Estimated Damaged Houses",
        int(filtered["Estimated Damaged Houses"].sum())
    )

    high_risk = filtered["Risk Level"].isin(
        ["High", "Very High"]
    ).sum()

    col4.metric("High-Risk Communities", int(high_risk))

    st.divider()

    st.subheader("Community Vulnerability Overview")

    if not filtered.empty:

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Vulnerability Scores")

        st.bar_chart(
            filtered.set_index("Community")["Vulnerability Score"]
        )

        st.subheader("Risk Level Distribution")

        risk_counts = filtered["Risk Level"].value_counts()

        st.bar_chart(risk_counts)

    else:
        st.info("No community records available for this district.")

    st.caption(
        "Sample data is simulated. Estimated counts are derived "
        "from percentages and are not verified field observations."
    )

# ---------------------------------
# COMMUNITY ASSESSMENT
# ---------------------------------

elif page == "Community Assessment":

    st.header("📝 Community Assessment Form")

    with st.form("community_form"):

        selected_district = st.selectbox(
            "District", available_districts
        )

        community = st.text_input("Village / Community Name")

        households = st.number_input(
            "Total Households", min_value=1, value=100
        )

        population = st.number_input(
            "Total Population", min_value=1, value=500
        )

        st.subheader("Community Vulnerability Indicators")

        exposure = st.slider(
            "Flood Exposure (%)", 0, 100, 50
        )

        damage = st.slider(
            "Housing Damage (%)", 0, 100, 30
        )

        social = st.slider(
            "Social Vulnerability (%)", 0, 100, 40
        )

        services = st.slider(
            "Essential Services Need (%)", 0, 100, 40
        )

        livelihood = st.slider(
            "Livelihood Loss (%)", 0, 100, 30
        )

        submitted = st.form_submit_button(
            "Submit Community Assessment"
        )

    if submitted:

        if not community.strip():
            st.error("Please enter a community name.")

        else:

            new_record = {
                "District": selected_district,
                "Community": community.strip(),
                "Households": int(households),
                "Population": int(population),
                "Flood Exposure": exposure,
                "Housing Damage": damage,
                "Social Vulnerability": social,
                "Essential Services Need": services,
                "Livelihood Loss": livelihood,
                "Data Source": "Manual Assessment"
            }

            st.session_state.assessments.append(new_record)

            st.success(
                "Community assessment submitted successfully!"
            )

            st.info(
                "The assessment is currently stored in the "
                "active application session only."
            )

# ---------------------------------
# VULNERABILITY ANALYSIS
# ---------------------------------

elif page == "Vulnerability Analysis":

    st.header("🔍 Community Vulnerability Analysis")

    if not filtered.empty:

        for _, row in filtered.iterrows():

            st.subheader(row["Community"])

            st.write("District:", row["District"])

            st.metric(
                "Vulnerability Score",
                f'{row["Vulnerability Score"]}/100'
            )

            st.write("Risk Level:", row["Risk Level"])

            st.progress(
                int(row["Vulnerability Score"])
            )

            st.write(
                "Flood Exposure:",
                f'{row["Flood Exposure"]}%'
            )

            st.write(
                "Social Vulnerability:",
                f'{row["Social Vulnerability"]}%'
            )

            st.write(
                "Essential Services Need:",
                f'{row["Essential Services Need"]}%'
            )

            st.divider()

    else:
        st.info("No community records available.")

# ---------------------------------
# NEEDS ASSESSMENT
# ---------------------------------

elif page == "Needs Assessment":

    st.header("🚑 Community Needs Assessment")

    if not filtered.empty:

        needs = pd.DataFrame({
            "Indicator": [
                "Essential Services Need",
                "Livelihood Loss",
                "Housing Damage"
            ],
            "Average Percentage": [
                filtered["Essential Services Need"].mean(),
                filtered["Livelihood Loss"].mean(),
                filtered["Housing Damage"].mean()
            ]
        })

        needs["Average Percentage"] = (
            needs["Average Percentage"].round(2)
        )

        st.dataframe(
            needs,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            needs.set_index("Indicator")
        )

        st.warning(
            "These are preliminary indicator estimates. "
            "They do not represent verified relief requirements."
        )

    else:
        st.info("No community records available.")


# ---------------------------------
# AI RESILIENCE ADVISOR
# ---------------------------------

elif page == "AI Resilience Advisor":

    st.header("🤖 AI Resilience Advisor")
    st.write(
        "Generate community-specific preparedness, response, and "
        "recovery recommendations from the indicators in this prototype."
    )

    st.warning(
        "Decision-support only. This tool does not issue official flood "
        "warnings, verify field conditions, determine beneficiary eligibility, "
        "or replace guidance from disaster-management authorities."
    )

    if filtered.empty:
        st.info("No community records are available for the selected district.")
    else:
        community_options = filtered["Community"].astype(str).tolist()
        selected_community = st.selectbox(
            "Choose a community",
            community_options,
            key="advisor_community"
        )

        selected_rows = filtered[
            filtered["Community"].astype(str) == selected_community
        ]

        if not selected_rows.empty:
            record = selected_rows.iloc[0]

            st.subheader(f'{record["Community"]} — {record["District"]}')
            metric1, metric2, metric3 = st.columns(3)
            metric1.metric("Vulnerability score", f'{record["Vulnerability Score"]}/100')
            metric2.metric("Risk band", record["Risk Level"])
            metric3.metric("Households", f'{int(record["Households"]):,}')

            st.caption(f'Data source: {record["Data Source"]}')

            if st.button("Generate AI Recommendations", type="primary"):
                try:
                    api_key = st.secrets["GROQ_API_KEY"]
                except Exception:
                    api_key = ""

                if not api_key:
                    st.error(
                        "Groq API key is not configured. Add GROQ_API_KEY "
                        "under your Streamlit app's Settings → Secrets."
                    )
                else:
                    community_data = {
                        "community": str(record["Community"]),
                        "district": str(record["District"]),
                        "households": int(record["Households"]),
                        "population": int(record["Population"]),
                        "flood_exposure_percent": float(record["Flood Exposure"]),
                        "housing_damage_percent": float(record["Housing Damage"]),
                        "social_vulnerability_percent": float(record["Social Vulnerability"]),
                        "essential_services_need_percent": float(record["Essential Services Need"]),
                        "livelihood_loss_percent": float(record["Livelihood Loss"]),
                        "prototype_vulnerability_score": float(record["Vulnerability Score"]),
                        "prototype_risk_band": str(record["Risk Level"]),
                        "data_source": str(record["Data Source"])
                    }

                    prompt = f"""
Prepare a concise, practical community flood-resilience advisory for
Khyber Pakhtunkhwa, Pakistan, using only the indicators below.

COMMUNITY INDICATORS:
{community_data}

Produce these sections:
1. Risk interpretation: explain what the indicators suggest, without
   presenting them as verified facts.
2. Priority needs: identify the most pressing service, shelter, housing,
   health, water/sanitation, protection, and livelihood concerns where
   supported by the indicators.
3. Immediate preparedness and response: give practical actions for the
   next 24–72 hours, conditional on an actual emergency and official guidance.
4. Early recovery: suggest realistic housing, livelihood, and service-restoration
   actions.
5. Coordination: specify what local authorities, community representatives,
   and NGOs could verify or coordinate.
6. Data gaps and verification: list field information that must be checked
   before decisions are made.

Use clear headings and actionable bullet points. Do not invent current
conditions, locations of shelters, available supplies, casualty figures,
weather forecasts, official warnings, or named service providers. Do not
rank individual households or decide who receives aid. Make clear that
the score is a prototype screening indicator, not a validated official index.
If the data source is Simulated Sample, prominently state that the figures
are simulated and recommendations are illustrative only.
"""

                    try:
                        with st.spinner("Preparing community recommendations..."):
                            client = Groq(api_key=api_key)
                            completion = client.chat.completions.create(
                                model="openai/gpt-oss-20b",
                                messages=[
                                    {
                                        "role": "system",
                                        "content": (
                                            "You are a careful disaster-risk-reduction "
                                            "and community-resilience planning assistant. "
                                            "Be practical, cautious, locally relevant, "
                                            "and transparent about uncertainty."
                                        )
                                    },
                                    {"role": "user", "content": prompt}
                                ],
                                temperature=0.3,
                                max_completion_tokens=1800,
                                include_reasoning=False
                            )

                        advice = completion.choices[0].message.content
                        st.session_state["last_advice"] = advice
                        st.session_state["last_advice_community"] = selected_community

                    except Exception as error:
                        st.error(
                            "The AI service could not complete the request. "
                            "Please try again. If the problem continues, check "
                            "your Groq API key, model availability, and API limits."
                        )
                        st.caption(f"Technical detail: {error}")

            if (
                st.session_state.get("last_advice")
                and st.session_state.get("last_advice_community") == selected_community
            ):
                st.divider()
                st.subheader("AI-Generated Resilience Recommendations")
                st.markdown(st.session_state["last_advice"])
                st.caption(
                    "Generated from the selected record only. Verify all "
                    "recommendations with local authorities and field teams."
                )


# ---------------------------------
# ABOUT PROJECT
# ---------------------------------

elif page == "About Project":

    st.header("About FloodResilience AI")

    st.write("""
    FloodResilience AI is an AI-powered community assessment
    and disaster resilience support platform.

    The project focuses on Khyber Pakhtunkhwa, Pakistan.

    Its objectives are:

    - Assess community vulnerability.
    - Identify flood-related needs.
    - Support relief prioritization.
    - Generate resilience recommendations.
    - Strengthen evidence-based disaster planning.
    """)

    st.info(
        "This is an initial decision-support prototype, "
        "not an operational flood forecasting or warning system."
    )

st.divider()

st.caption(
    "FloodResilience AI | HEC-ASPIRE Cohort 12 Hackathon | 2026"
)
