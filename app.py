
import json
from pathlib import Path
from datetime import date
import uuid

import streamlit as st
import pandas as pd
import plotly.express as px
import os
import requests
from bs4 import BeautifulSoup

DATA_FOLDER = "Data"
CAMPAIGN_FILE = os.path.join(DATA_FOLDER, "performance_campaigns.csv")

os.makedirs(DATA_FOLDER, exist_ok=True)

if not os.path.exists(CAMPAIGN_FILE):
    pd.DataFrame(columns=[
        "Campaign Name",
        "Platform",
        "Impressions",
        "Clicks",
        "Spend",
        "Conversions",
        "Revenue"
    ]).to_csv(CAMPAIGN_FILE, index=False)

# Local demo storage. This file is created only after the first campaign is saved.
DATA_FILE = Path(__file__).parent / "data" / "campaigns.json"


def load_campaigns():
    """Return locally saved planned campaigns, or an empty list on first use."""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            campaigns = json.load(file)
        return campaigns if isinstance(campaigns, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_campaigns(campaigns):
    """Save planned campaigns locally. No data is sent to ad platforms."""
    DATA_FILE.parent.mkdir(exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(campaigns, file, indent=2, ensure_ascii=False)


def delete_campaign(campaign_id):
    campaigns = load_campaigns()
    save_campaigns(
        [campaign for campaign in campaigns if campaign["id"] != campaign_id]
    )

# PAGE SETTINGS
st.set_page_config(
    page_title="MarketPilot",
    page_icon="🚀",
    layout="wide"
)

# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background-color: #F5F7FB;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
[data-testid="stSidebar"] {
    background-color: #111827;
}
[data-testid="stSidebar"] * {
    color: white;
}
h1, h2, h3 {
    color: #172033;
}
[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}
[data-testid="stMetricLabel"] {
    color: #64748B;
}
[data-testid="stMetricValue"] {
    color: #172033;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
st.sidebar.title("🚀 MarketPilot")
st.sidebar.caption("ALL-IN-ONE DIGITAL MARKETING TOOL")
st.sidebar.divider()

st.sidebar.markdown("### Navigation")

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "📊 Dashboard",
        "📢 Campaign Planner",
        "🔍 SEO Analyzer",
        "📱 Social Media Planner",
        "📈 Performance Analyzer",
        "💾 Saved Campaigns",
        "⚖️ Campaign Comparison",
        "📑 Analytics & Reports"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.caption("🚀 MarketPilot v1.0")
st.sidebar.caption("Digital Marketing Portfolio Project")
st.sidebar.divider()
st.sidebar.caption("Version 1.0 | Demo Project")

# DASHBOARD
if menu == "📊 Dashboard":

    st.title("📊 Marketing Dashboard")
    st.write("Welcome to MarketPilot!")
    st.caption("Your digital marketing performance overview.")

    # DATA FILES
    data_folder = Path("data")

    planned_file = data_folder / "planned_campaigns.csv"
    performance_file = data_folder / "performance_campaigns.csv"
    social_file = data_folder / "social_posts.csv"

    # LOAD DATA
    planned = pd.read_csv(planned_file) if planned_file.exists() else pd.DataFrame()
    performance = pd.read_csv(performance_file) if performance_file.exists() else pd.DataFrame()
    social = pd.read_csv(social_file) if social_file.exists() else pd.DataFrame()

    # SAFE NUMERIC CONVERSION
    numeric_columns = [
        "Impressions", "Clicks",
        "Spend", "Conversions", "Revenue"
    ]

    for column in numeric_columns:
        if column in performance.columns:
            performance[column] = pd.to_numeric(
                performance[column],
                errors="coerce"
            ).fillna(0)

    # KPI CALCULATIONS
    total_campaigns = len(planned)

    total_impressions = performance["Impressions"].sum() if "Impressions" in performance.columns else 0

    total_clicks = performance["Clicks"].sum() if "Clicks" in performance.columns else 0

    total_conversions = performance["Conversions"].sum() if "Conversions" in performance.columns else 0

    total_spend = performance["Spend"].sum() if "Spend" in performance.columns else 0

    total_revenue = performance["Revenue"].sum() if "Revenue" in performance.columns else 0

    overall_roas = total_revenue / total_spend if total_spend > 0 else 0

    total_social_posts = len(social)

    # KPI CARDS
    st.subheader("📈 Marketing Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Campaigns", total_campaigns)
    col2.metric("Total Impressions", f"{total_impressions:,.0f}")
    col3.metric("Total Clicks", f"{total_clicks:,.0f}")
    col4.metric("Conversions", f"{total_conversions:,.0f}")

    col5, col6, col7 = st.columns(3)

    col5.metric("Total Ad Spend", f"₹{total_spend:,.2f}")
    col6.metric("Overall ROAS", f"{overall_roas:.2f}x")
    col7.metric("Social Media Posts", total_social_posts)

    st.divider()

    # CAMPAIGN PERFORMANCE
    st.subheader("📊 Campaign Performance")

    if not performance.empty and "Campaign Name" in performance.columns:

        chart_columns = [
            col for col in ["Clicks", "Conversions"]
            if col in performance.columns
        ]

        if chart_columns:

            chart_data = performance.groupby(
                "Campaign Name"
            )[chart_columns].sum().reset_index()
            fig = px.bar(
                chart_data,
                x="Campaign Name",
                y=chart_columns,
                barmode="group",
                title="Campaign-wise Performance",
                text_auto=True
            )

            fig.update_traces(textposition="outside")
            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Performance data is not available yet.")

    else:
        st.info("No campaign performance data available. Analyze and save a campaign to see results.")

    st.divider()

    # MARKETING INSIGHTS
    st.subheader("💡 Marketing Insights")

    if performance.empty:

        st.info("Start analyzing campaigns to generate marketing insights.")

    else:

        st.info(f"Your campaigns generated {total_clicks:,.0f} clicks.")

        st.success(f"Total conversions recorded: {total_conversions:,.0f}.")

        if total_spend > 0:
            st.info(f"Your overall Return on Ad Spend is {overall_roas:.2f}x.")
        else:
            st.warning("Add campaign spending data to calculate ROAS.")

    st.divider()

    # RECENT CAMPAIGNS
    st.subheader("📋 Recent Campaigns")

    if not planned.empty:

        recent_campaigns = planned.copy()

        if "Start Date" in recent_campaigns.columns:
            recent_campaigns = recent_campaigns.sort_values(
                "Start Date",
                ascending=False
            )

        st.dataframe(
            recent_campaigns.drop(columns=["ID"], errors="ignore").tail(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No planned campaigns available. Create your first campaign in Campaign Planner.")

elif menu == "📢 Campaign Planner":

    st.title("🎯 Campaign Planner")
    st.write("Create and manage your marketing campaigns.")

    st.info("Demo planner only. No actual ads will be launched.")

    # Create data folder
    data_folder = Path("data")
    data_folder.mkdir(exist_ok=True)

    file_path = data_folder / "planned_campaigns.csv"

    # Load existing campaigns
    if file_path.exists():
        campaigns = pd.read_csv(file_path)

        # Remove duplicate column names
        campaigns = campaigns.loc[
            :, ~campaigns.columns.duplicated()
        ].copy()

    else:
        campaigns = pd.DataFrame(columns=[
            "ID", "Campaign Name", "Platform",
            "Objective", "Target Audience",
            "Budget", "Start Date", "End Date"
        ])

    st.subheader("Create New Campaign")

    with st.form("campaign_form"):

        campaign_name = st.text_input(
            "Campaign Name",
            placeholder="Example: Digital Marketing Course"
        )

        platform = st.selectbox(
            "Select Platform",
            ["Google Ads", "Meta Ads", "Performance Analyzer"]
        )
        

        objective = st.selectbox(
            "Campaign Objective",
            [
                "Brand Awareness",
                "Website Traffic",
                "Lead Generation",
                "Sales and Conversions"
            ]
        )

        audience = st.text_input(
            "Target Audience",
            placeholder="Example: College Students, Freshers"
        )

        budget = st.number_input(
            "Planned Budget (₹)",
            min_value=100,
            value=1000,
            step=100
        )

        start_date = st.date_input(
            "Start Date",
            value=date.today()
        )

        end_date = st.date_input(
            "End Date",
            value=date.today()
        )

        submit = st.form_submit_button(
            "Save Campaign"
        )

    if submit:

        if not campaign_name.strip():
            st.error("Please enter a campaign name.")

        elif not audience.strip():
            st.error("Please enter your target audience.")

        elif end_date < start_date:
            st.error("End date must be after start date.")

        else:
            new_campaign = {
                "ID": uuid.uuid4().hex[:8],
                "Campaign Name": campaign_name,
                "Platform": platform,
                "Objective": objective,
                "Target Audience": audience,
                "Budget": budget,
                "Start Date": str(start_date),
                "End Date": str(end_date)
            }

            campaigns = pd.concat(
                [campaigns, pd.DataFrame([new_campaign])],
                ignore_index=True
            )

            campaigns.to_csv(file_path, index=False)

            st.success("Campaign saved successfully!")
            st.rerun()

    st.divider()

    # Display campaigns
    st.subheader("Saved Campaigns")


    if "ID" not in campaigns.columns:
        campaigns["ID"] = [
            uuid.uuid4().hex[:8]
            for _ in range(len(campaigns))
        ]
    # Campaign Status Calculation
    today = date.today()

    campaigns["Start Date"] = pd.to_datetime(
        campaigns["Start Date"],
        errors="coerce"
    ).dt.date

    campaigns["End Date"] = pd.to_datetime(
        campaigns["End Date"],
        errors="coerce"
    ).dt.date

    campaigns["Status"] = "Active"

    campaigns.loc[
        campaigns["Start Date"].apply(
            lambda x: x is not None and pd.notna(x) and x > today
        ),
        "Status"
    ] = "Upcoming"

    campaigns.loc[
        campaigns["End Date"].apply(
            lambda x: x is not None and pd.notna(x) and x < today
        ),
        "Status"
    ] = "Completed"

    campaigns.loc[
        campaigns["Start Date"].isna() |
        campaigns["End Date"].isna(),
        "Status"
    ] = "Date Missing"

    
    if not campaigns.empty:
        st.subheader("📊 Campaign Overview")

        total_campaigns = len(campaigns)

        active_campaigns = (
            campaigns["Status"] == "Active"
        ).sum()

        upcoming_campaigns = (
            campaigns["Status"] == "Upcoming"
        ).sum()

        completed_campaigns = (
            campaigns["Status"] == "Completed"
        ).sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Campaigns", total_campaigns)
        col2.metric("Active", active_campaigns)
        col3.metric("Upcoming", upcoming_campaigns)
        col4.metric("Completed", completed_campaigns)
        
        st.divider()
        st.subheader("📈 Platform-wise Campaigns")

        platform_counts = campaigns["Platform"].value_counts().reset_index()

        platform_counts.columns = [
            "Platform",
            "Campaign Count"
        ]

        fig = px.bar(
            platform_counts,
            x="Platform",
            y="Campaign Count",
            color="Platform",
            title="Campaigns by Platform",
            text="Campaign Count"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
        st.divider()
        st.subheader("💰 Campaign Budget Overview")

        total_budget = campaigns["Budget"].sum()

        st.metric(
            "Total Planned Budget",
            f"₹{total_budget:,.2f}"
        )

        budget_by_platform = (
            campaigns.groupby("Platform")["Budget"]
            .sum()
            .reset_index()
        )

        fig_budget = px.pie(
            budget_by_platform,
            names="Platform",
            values="Budget",
            title="Budget Distribution by Platform"
        )

        st.plotly_chart(
            fig_budget,
            use_container_width=True
        )

        search_query = st.text_input(
            "🔍 Search Campaign by Name",
            key="search_campaign"
        )

        filtered_campaigns = campaigns[
            campaigns["Campaign Name"].astype(str).str.contains(
                search_query,
                case=False,
                na=False
            )
        ]

        
        st.subheader("Filter by Platform")

        selected_platform = st.selectbox(
            "Choose Platform",
            ["All Platforms"] + sorted(
                campaigns["Platform"].dropna().unique().tolist()
            ),
            key="filter_campaign_platform"
        )

        if selected_platform != "All Platforms":
            filtered_campaigns = filtered_campaigns[
                filtered_campaigns["Platform"] == selected_platform
            ]

        st.dataframe(
                    filtered_campaigns.drop(columns=["ID"]),
                    use_container_width=True,
                    hide_index=True
                )
        campaign_names = dict(zip(
            filtered_campaigns["ID"].astype(str),
            filtered_campaigns["Campaign Name"]
        ))

        selected_id = st.selectbox(
            "Select campaign to delete",
            options=list(campaign_names.keys()),
            format_func=lambda x: campaign_names.get(x, x)
        )

        if st.button("Delete Selected Campaign"):

            campaigns = campaigns[
                campaigns["ID"].astype(str) != selected_id
            ]

            campaigns.to_csv(file_path, index=False)

            st.success("Campaign deleted!")
            st.rerun()
            st.divider()
       
        st.subheader("✏️ Edit Campaign")

        edit_id = st.selectbox(
            "Select campaign to edit",
            options=list(campaign_names.keys()),
            format_func=lambda x: campaign_names.get(x, x),
            key="edit_campaign_id"
        )

        selected_campaign = campaigns[
            campaigns["ID"].astype(str) == str(edit_id)
        ]

        if selected_campaign.empty:
            st.warning("Please select a valid campaign.")
            st.stop()

        selected_campaign = selected_campaign.iloc[0]

        with st.form("edit_campaign_form"):

            edit_name = st.text_input(
                "Campaign Name",
                value=selected_campaign["Campaign Name"],
                key="edit_campaign_name"
            )

            platforms = [
                "Google Ads",
                "Meta Ads",
                "Instagram",
                "YouTube",
                "Performance Analyzer"
            ]

            current_platform = str(selected_campaign["Platform"])

            if current_platform not in platforms:
                platforms.append(current_platform)

            edit_platform = st.selectbox(
                "Platform",
                platforms,
                index=platforms.index(current_platform),
                key="edit_campaign_platform"
            )

            edit_objective = st.text_input(
                "Objective",
                value=selected_campaign["Objective"],
                key="edit_campaign_objective"
            )

            edit_audience = st.text_input(
                "Target Audience",
                value=selected_campaign["Target Audience"],
                key="edit_target_audience"
            )

            edit_budget = st.number_input(
                "Budget",
                min_value=0.0,
                value=float(selected_campaign["Budget"]),
                key="edit_campaign_budget"
            )

            edit_start_date = st.date_input(
                "Start Date",
                value=pd.to_datetime(
                    selected_campaign["Start Date"]
                ).date(),
                key="edit_campaign_start_date"
            )

            edit_end_date = st.date_input(
                "End Date",
                value=pd.to_datetime(
                    selected_campaign["End Date"]
                ).date(),
                key="edit_campaign_end_date"
            )

            update_button = st.form_submit_button(
                "Update Campaign"
            )

        if update_button:

            campaigns.loc[
                campaigns["ID"].astype(str) == edit_id,
                [
                    "Campaign Name",
                    "Platform",
                    "Objective",
                    "Target Audience",
                    "Budget",
                    "Start Date",
                    "End Date"
                ]
            ] = [
                edit_name,
                edit_platform,
                edit_objective,
                edit_audience,
                edit_budget,
                str(edit_start_date),
                str(edit_end_date)
            ]

            campaigns.to_csv(file_path, index=False)

            st.success("Campaign updated successfully!")
            st.rerun()
            
    else:
        st.info("No campaigns available.")


elif menu == "📈 Performance Analyzer":

    st.title("📈 Performance Analyzer")
    st.write("Enter campaign results manually or upload a CSV to analyze performance.")

    st.subheader("Enter Campaign Results")
    with st.form("performance_manual_form"):
        campaign_name = st.text_input("Campaign Name", value="My Campaign")
        platform = st.selectbox("Platform", ["Google Ads", "Meta Ads", "Instagram", "YouTube", "Other"])
        c1, c2, c3 = st.columns(3)
        impressions = c1.number_input("Impressions", min_value=0, value=10000, step=100)
        clicks = c2.number_input("Clicks", min_value=0, value=500, step=10)
        spend = c3.number_input("Spend (₹)", min_value=0.0, value=2500.0, step=100.0)
        c4, c5 = st.columns(2)
        conversions = c4.number_input("Conversions", min_value=0, value=25, step=1)
        revenue = c5.number_input("Revenue (₹)", min_value=0.0, value=10000.0, step=100.0)
        analyze_manual = st.form_submit_button("Analyze Performance")

    if analyze_manual:
        ctr = clicks / impressions * 100 if impressions else 0
        cpc = spend / clicks if clicks else 0
        cpa = spend / conversions if conversions else 0
        roas = revenue / spend if spend else 0
        st.subheader("Performance Summary")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("CTR", f"{ctr:.2f}%")
        c2.metric("CPC", f"₹{cpc:.2f}")
        c3.metric("CPA", f"₹{cpa:.2f}")
        c4.metric("ROAS", f"{roas:.2f}x")
        st.dataframe(pd.DataFrame([{"Campaign Name": campaign_name, "Platform": platform, "Impressions": impressions, "Clicks": clicks, "Spend": spend, "Conversions": conversions, "Revenue": revenue}]), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Or Analyze a CSV")
    performance_path = Path(DATA_FOLDER) / "performance_campaigns.csv"
    if performance_path.exists():
        performance_data = pd.read_csv(performance_path)
    else:
        performance_data = pd.DataFrame()

    uploaded_performance = st.file_uploader("Upload campaign performance CSV", type=["csv"], key="performance_csv_upload")
    if uploaded_performance is not None:
        try:
            performance_data = pd.read_csv(uploaded_performance)
            st.success("Performance data uploaded.")
        except Exception as error:
            st.error(f"Unable to read CSV file: {error}")
            performance_data = pd.DataFrame()

    required_metrics = ["Impressions", "Clicks", "Spend", "Conversions", "Revenue"]
    if not performance_data.empty and all(column in performance_data.columns for column in required_metrics):
        for column in required_metrics:
            performance_data[column] = pd.to_numeric(performance_data[column], errors="coerce").fillna(0)
        st.subheader("CSV Campaign Data")
        st.dataframe(performance_data, use_container_width=True, hide_index=True)
    elif not performance_data.empty:
        st.warning("CSV needs these columns: Impressions, Clicks, Spend, Conversions, Revenue.")
elif menu == "🔍 SEO Analyzer":

    st.title("🔍 SEO Analyzer")
    st.subheader("🌐 Website SEO Analysis")

    website_url = st.text_input(
        "Enter Website URL",
        placeholder="https://example.com",
        key="seo_website_url"
    )

    analyze_seo = st.button(
        "🔍 Analyze Website",
        key="analyze_seo_button"
    )
    if analyze_seo:

        if not website_url.startswith(("http://", "https://")):
            st.error("Please enter a valid website URL.")

        else:
            try:
                response = requests.get(
                    website_url,
                    timeout=10,
                    headers={
                        "User-Agent": "Mozilla/5.0"
                    }
                )

                response.raise_for_status()

                soup = BeautifulSoup(
                    response.text,
                    "html.parser"
                )

                st.success("Website fetched successfully!")
                st.subheader("📋 SEO Analysis Results")
                st.write("---")
                st.subheader("🌐 Website Information")

                st.info(f"Website URL: {website_url}")

                st.write(
                    "HTTP Status Code:",
                    response.status_code
                )

                st.write(
                    "Content Type:",
                    response.headers.get("Content-Type", "Unknown")
                )

                # Extract SEO Title
                title_tag = soup.find("title")

                if title_tag:
                    seo_title = title_tag.get_text(strip=True)
                    st.write("**SEO Title:**", seo_title)
                    st.write("Title Length:", len(seo_title), "characters")
                    if 30 <= len(seo_title) <= 60:
                        st.success("Good! SEO Title length looks suitable.")

                    elif len(seo_title) < 30:
                        st.warning("SEO Title is too short. Consider adding more details.")

                    else:
                        st.warning("SEO Title is too long. Consider shortening it.")
                else:
                    st.warning("SEO Title is missing!")
                                    # Extract Meta Description
                meta_description = soup.find(
                    "meta",
                    attrs={"name": "description"}
                )

                if meta_description and meta_description.get("content"):
                    description = meta_description["content"]

                    st.write("**Meta Description:**", description)

                    st.write(
                        "Description Length:",
                        len(description),
                        "characters"
                    )
                    if 120 <= len(description) <= 160:
                        st.success("Good! Meta Description length looks suitable.")

                    elif len(description) < 120:
                        st.warning("Meta Description is too short.")

                    else:
                        st.warning("Meta Description is too long.")
                else:
                    st.warning("Meta Description is missing!")
                                    # Extract H1 Heading
                st.write("---")
                st.subheader("🏷️ H1 Heading Analysis")

                h1_tags = soup.find_all("h1")

                if h1_tags:
                    st.write("H1 Heading Count:", len(h1_tags))

                    for index, heading in enumerate(h1_tags, start=1):
                        st.write(f"H1 Heading {index}:", heading.get_text(strip=True))

                    if len(h1_tags) == 1:
                        st.success("Good! Website has one H1 heading.")
                    else:
                        st.warning("SEO Tip: Try to use only one main H1 heading.")

                else:
                    st.error("H1 Heading is missing!")
                                    # Image Alt Text Analysis
                st.write("---")
                st.subheader("🖼️ Image Alt Text Analysis")

                images = soup.find_all("img")

                total_images = len(images)

                missing_alt = [
                    img for img in images
                    if not img.get("alt", "").strip()
                ]

                st.write("Total Images:", total_images)
                st.write("Images Missing Alt Text:", len(missing_alt))

                if total_images == 0:
                    st.info("No images found on this website.")

                elif len(missing_alt) == 0:
                    st.success("Great! All images have Alt Text.")

                else:
                    st.warning(
                        f"{len(missing_alt)} images are missing Alt Text."
                    )
                                    # Canonical URL Analysis
                st.write("---")
                st.subheader("🔗 Canonical URL Analysis")

                canonical_tag = soup.find(
                    "link",
                    rel="canonical"
                )

                if canonical_tag and canonical_tag.get("href"):
                    canonical_url = canonical_tag["href"]

                    st.write("Canonical URL:", canonical_url)
                    st.success("Canonical URL is present.")

                else:
                    st.warning("Canonical URL is missing!")
                                    # Meta Robots Analysis
                st.write("---")
                st.subheader("🤖 Meta Robots Analysis")

                robots_tag = soup.find(
                    "meta",
                    attrs={"name": "robots"}
                )

                if robots_tag and robots_tag.get("content"):
                    robots_content = robots_tag["content"]

                    st.write("Meta Robots:", robots_content)
                    st.success("Meta Robots tag is present.")

                else:
                    st.info(
                        "Meta Robots tag is not specified. "
                        "Search engines may follow default instructions."
                    )
                                    # Basic SEO Score Calculation
                st.write("---")
                st.subheader("📊 Basic SEO Score")

                seo_score = 0

                if title_tag:
                    seo_score += 20

                if meta_description and meta_description.get("content"):
                    seo_score += 20

                if len(h1_tags) == 1:
                    seo_score += 20

                if total_images > 0 and len(missing_alt) == 0:
                    seo_score += 20

                if canonical_tag and canonical_tag.get("href"):
                    seo_score += 20

                score_col1, score_col2 = st.columns(2)

                with score_col1:
                    st.metric(
                        label="Overall SEO Score",
                        value=f"{seo_score}/100"
                    )

                with score_col2:
                    st.metric(
                        label="SEO Health",
                        value=(
                            "Excellent" if seo_score >= 80
                            else "Average" if seo_score >= 50
                            else "Needs Improvement"
                        )
                    )

                st.progress(seo_score / 100)
                st.write("---")
                st.subheader("📈 SEO Audit Overview")

                metric_col1, metric_col2, metric_col3 = st.columns(3)

                with metric_col1:
                    st.metric(
                        "Total Images",
                        total_images
                    )

                with metric_col2:
                    st.metric(
                        "Missing Alt Text",
                        len(missing_alt)
                    )

                with metric_col3:
                    st.metric(
                        "H1 Headings",
                        len(h1_tags)
                    )
                st.write("---")
                st.subheader("📊 SEO Score Breakdown")

                score_data = pd.DataFrame({
                    "SEO Factor": [
                        "SEO Title",
                        "Meta Description",
                        "H1 Heading",
                        "Image Alt Text",
                        "Canonical URL"
                    ],
                    "Score": [
                        20 if title_tag else 0,
                        20 if meta_description and meta_description.get("content") else 0,
                        20 if len(h1_tags) == 1 else 0,
                        20 if total_images > 0 and len(missing_alt) == 0 else 0,
                        20 if canonical_tag and canonical_tag.get("href") else 0
                    ]
                })

                fig = px.bar(
                    score_data,
                    x="SEO Factor",
                    y="Score",
                    title="SEO Performance Breakdown",
                    range_y=[0, 20],
                    text="Score"
                )
                st.plotly_chart(fig, use_container_width=True)
                                # Download SEO Audit Report
                st.write("---")
                st.subheader("📥 Download SEO Audit Report")

                seo_report = pd.DataFrame({
                    "SEO Factor": [
                        "SEO Title",
                        "Meta Description",
                        "H1 Heading",
                        "Image Alt Text",
                        "Canonical URL"
                    ],
                    "Status": [
                        "Present" if title_tag else "Missing",
                        "Present" if meta_description and meta_description.get("content") else "Missing",
                        "Good" if len(h1_tags) == 1 else "Needs Improvement",
                        "Good" if total_images > 0 and len(missing_alt) == 0 else "Needs Improvement",
                        "Present" if canonical_tag and canonical_tag.get("href") else "Missing"
                    ]
                })

                seo_report.loc[len(seo_report)] = [
                    "Overall SEO Score",
                    f"{seo_score}/100"
                ]

                csv_report = seo_report.to_csv(index=False).encode("utf-8")

                st.download_button(
                    label="⬇️ Download SEO Report",
                    data=csv_report,
                    file_name="MarketPilot_SEO_Report.csv",
                    mime="text/csv"
                )

        
                if seo_score >= 80:
                    st.success("Good! Your basic on-page SEO looks healthy.")

                elif seo_score >= 50:
                    st.warning("Your website needs some SEO improvements.")

                else:
                    st.error("Your website needs major on-page SEO improvements.")
                                    # SEO Improvement Recommendations
                st.write("---")
                st.subheader("💡 SEO Improvement Recommendations")

                recommendations = []

                if not title_tag:
                    recommendations.append("Add an SEO title to your website.")

                if not meta_description or not meta_description.get("content"):
                    recommendations.append("Add a meta description.")

                if len(h1_tags) == 0:
                    recommendations.append("Add a main H1 heading.")

                elif len(h1_tags) > 1:
                    recommendations.append("Use only one main H1 heading.")

                if len(missing_alt) > 0:
                    recommendations.append(
                        f"Add Alt Text to {len(missing_alt)} images."
                    )

                if not canonical_tag:
                    recommendations.append("Add a canonical URL.")

                if recommendations:
                    for index, recommendation in enumerate(
                        recommendations, start=1
                    ):
                        st.warning(f"{index}. {recommendation}")
                else:
                    st.success("No major issues found in these basic SEO checks!")
                                    # SEO Audit Summary
                st.write("---")
                st.subheader("📝 SEO Audit Summary")

                total_checks = 5

                passed_checks = sum([
                    bool(title_tag),
                    bool(meta_description and meta_description.get("content")),
                    len(h1_tags) == 1,
                    total_images > 0 and len(missing_alt) == 0,
                    bool(canonical_tag and canonical_tag.get("href"))
                ])

                failed_checks = total_checks - passed_checks

                summary_col1, summary_col2, summary_col3 = st.columns(3)

                with summary_col1:
                    st.metric("Total Checks", total_checks)

                with summary_col2:
                    st.metric("Passed", passed_checks)

                with summary_col3:
                    st.metric("Needs Improvement", failed_checks)

                st.write(
                    f"Your website passed {passed_checks} "
                    f"out of {total_checks} basic SEO checks."
                )

            except requests.RequestException as e:
                st.error(f"Unable to fetch website: {e}")
    st.write("Analyze your website content and improve basic SEO.")

    st.info("Rule-based SEO analysis | Demo tool")

    st.subheader("Website SEO Details")

    with st.form("seo_form"):

        keyword = st.text_input(
            "Focus Keyword",
            placeholder="Example: Digital Marketing Course"
        )

        page_title = st.text_input(
            "SEO Page Title",
            placeholder="Learn Digital Marketing Online"
        )

        meta_description = st.text_area(
            "Meta Description",
            placeholder="Write your page description..."
        )

        h1_heading = st.text_input(
            "H1 Heading",
            placeholder="Digital Marketing for Beginners"
        )

        page_url = st.text_input(
            "Page URL",
            placeholder="https://example.com/digital-marketing"
        )

        content = st.text_area(
            "Website Content",
            placeholder="Paste your website content here...",
            height=180
        )

        analyze = st.form_submit_button(
            "Analyze SEO"
        )

    if analyze:

        if not keyword.strip():
            st.error("Please enter a focus keyword.")

        elif not page_title.strip():
            st.error("Please enter an SEO page title.")

        elif not content.strip():
            st.error("Please enter website content.")

        else:

            keyword_lower = keyword.strip().lower()
            title_lower = page_title.lower()
            meta_lower = meta_description.lower()
            h1_lower = h1_heading.lower()
            content_lower = content.lower()

            word_count = len(content.split())

            keyword_count = content_lower.count(keyword_lower)

            density = (
                keyword_count / word_count * 100
                if word_count > 0 else 0
            )

            title_length = len(page_title)
            meta_length = len(meta_description)

            title_check = keyword_lower in title_lower
            meta_check = keyword_lower in meta_lower
            h1_check = keyword_lower in h1_lower
            content_check = keyword_count > 0

            st.divider()

            st.subheader("SEO Analysis Results")

            col1, col2, col3 = st.columns(3)

            col1.metric("Word Count", word_count)
            col2.metric("Keyword Count", keyword_count)
            col3.metric("Keyword Density", f"{density:.2f}%")

            st.subheader("SEO Checklist")

            checks = {
                "Keyword in Page Title": title_check,
                "Keyword in Meta Description": meta_check,
                "Keyword in H1 Heading": h1_check,
                "Keyword in Content": content_check,
                "Title Length (30–60 characters)": (
                    30 <= title_length <= 60
                ),
                "Meta Description (120–160 characters)": (
                    120 <= meta_length <= 160
                ),
                "Content has at least 300 words": (
                    word_count >= 300
                )
            }

            passed = 0

            for check, result in checks.items():

                if result:
                    st.success("✓ " + check)
                    passed += 1

                else:
                    st.warning("✗ " + check)

            score = round(passed / len(checks) * 100)

            st.subheader("Basic SEO Score")

            st.progress(score / 100)

            st.metric("SEO Checklist Score", f"{score}/100")

            st.subheader("Improvement Suggestions")

            suggestions = []

            if not title_check:
                suggestions.append(
                    "Include your focus keyword in the page title."
                )

            if not meta_check:
                suggestions.append(
                    "Include your focus keyword in the meta description."
                )

            if not h1_check:
                suggestions.append(
                    "Include your focus keyword in the H1 heading."
                )

            if not content_check:
                suggestions.append(
                    "Use your focus keyword naturally in the content."
                )

            if not 30 <= title_length <= 60:
                suggestions.append(
                    "Review your page title length."
                )

            if not 120 <= meta_length <= 160:
                suggestions.append(
                    "Review your meta description length."
                )

            if word_count < 300:
                suggestions.append(
                    "Consider adding more useful and relevant content."
                )

            if not suggestions:
                st.success(
                    "All basic SEO checklist checks passed!"
                )

            else:
                for suggestion in suggestions:
                    st.write("👉 " + suggestion)

            st.caption(
                "This score measures only the checklist above. "
                "It is not a Google ranking score."
            )


elif menu == "📱 Social Media Planner":

    st.title("📱 Social Media Planner")
    st.write("Plan and organize your social media content.")

    st.info("Content planning tool only. No posts will be published automatically.")

    # Create data folder
    data_folder = Path("data")
    data_folder.mkdir(exist_ok=True)

    file_path = data_folder / "social_posts.csv"

    # Load saved posts
    columns = [
        "ID", "Platform", "Post Title",
        "Content Type", "Caption", "Hashtags",
        "Publish Date", "Objective"
    ]

    if file_path.exists():
        posts = pd.read_csv(file_path)
    else:
        posts = pd.DataFrame(columns=columns)
            # Social Media Dashboard
            # Social Media Dashboard
    st.subheader("📊 Social Media Overview")

    total_posts = len(posts)

    instagram_posts = len(posts[posts["Platform"] == "Instagram"])
    facebook_posts = len(posts[posts["Platform"] == "Facebook"])
    linkedin_posts = len(posts[posts["Platform"] == "LinkedIn"])
    youtube_posts = len(posts[posts["Platform"] == "YouTube"])
    x_posts = len(posts[posts["Platform"] == "X"])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Posts", total_posts)

    with col2:
        st.metric("Instagram", instagram_posts)

    with col3:
        st.metric("Facebook", facebook_posts)

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric("LinkedIn", linkedin_posts)

    with col5:
        st.metric("YouTube", youtube_posts)

    with col6:
        st.metric("X", x_posts)
            # Platform-wise Post Distribution
    st.write("---")
    st.subheader("📊 Platform-wise Post Distribution")

    if not posts.empty:

        platform_data = (
            posts["Platform"]
            .value_counts()
            .reset_index()
        )

        platform_data.columns = ["Platform", "Posts"]

        fig = px.pie(
            platform_data,
            names="Platform",
            values="Posts",
            title="Social Media Platform Distribution",
            hole=0.4
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Create posts to view platform distribution.")
            # Content Type Distribution
    st.divider()
    st.subheader("📊 Content Type Distribution")

    if not posts.empty:

        content_data = (
            posts["Content Type"]
            .value_counts()
            .reset_index()
        )

        content_data.columns = ["Content Type", "Posts"]

        fig = px.bar(
            content_data,
            x="Content Type",
            y="Posts",
            title="Posts by Content Type",
            text="Posts"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Create posts to view content type distribution.")

    st.subheader("Create Social Media Post")

    with st.form("social_media_form"):

        platform = st.selectbox(
            "Select Platform",
            ["Instagram", "Facebook", "LinkedIn",
             "YouTube", "X"]
        )

        post_title = st.text_input(
            "Post Title",
            placeholder="Example: Digital Marketing Tips"
        )

        content_type = st.selectbox(
            "Content Type",
            ["Reel", "Image", "Carousel", "Text", "Video"]
        )

        caption = st.text_area(
            "Post Caption",
            placeholder="Write your social media caption...",
            height=120
        )

        hashtags = st.text_input(
            "Hashtags",
            placeholder="#DigitalMarketing #SEO #Marketing"
        )

        objective = st.selectbox(
            "Post Objective",
            [
                "Brand Awareness",
                "Engagement",
                "Website Traffic",
                "Lead Generation",
                "Education"
            ]
        )

        publish_date = st.date_input(
            "Planned Publishing Date",
            value=date.today()
        )

        submit = st.form_submit_button(
            "Save Content Plan"
        )

    # Save post
    if submit:

        if not post_title.strip():
            st.error("Please enter a post title.")

        elif not caption.strip():
            st.error("Please enter a caption.")

        else:

            new_post = {
                "ID": uuid.uuid4().hex[:8],
                "Platform": platform,
                "Post Title": post_title,
                "Content Type": content_type,
                "Caption": caption,
                "Hashtags": hashtags,
                "Publish Date": str(publish_date),
                "Objective": objective
            }

            posts = pd.concat(
                [posts, pd.DataFrame([new_post])],
                ignore_index=True
            )

            posts.to_csv(file_path, index=False)

            st.success("Content plan saved successfully!")

            st.rerun()

    st.divider()

    # Display content calendar
    st.subheader("📅 Content Calendar")

        # Platform Filter
    if not posts.empty:

        selected_platform = st.selectbox(
            "Filter by Platform",
            ["All Platforms", "Instagram", "Facebook",
             "LinkedIn", "YouTube", "X"]
        )

        if selected_platform == "All Platforms":
            display_posts = posts.copy()
        else:
            display_posts = posts[
                posts["Platform"] == selected_platform
            ]

        # Date Filter
        st.write("### 📅 Filter by Date")

        date_filter = st.selectbox(
            "Select Date Range",
            [
                "All Dates",
                "Today",
                "Upcoming 7 Days",
                "This Month"
            ]
        )

        display_posts["Publish Date"] = pd.to_datetime(
            display_posts["Publish Date"]
        )

        if date_filter == "Today":
            display_posts = display_posts[
                display_posts["Publish Date"].dt.date == date.today()
            ]

        elif date_filter == "Upcoming 7 Days":
            today = pd.Timestamp(date.today())
            next_week = today + pd.Timedelta(days=7)

            display_posts = display_posts[
                (display_posts["Publish Date"] >= today) &
                (display_posts["Publish Date"] <= next_week)
            ]

        elif date_filter == "This Month":
            today = date.today()

            display_posts = display_posts[
                (display_posts["Publish Date"].dt.month == today.month) &
                (display_posts["Publish Date"].dt.year == today.year)
            ]
                    # Search Posts
        search_query = st.text_input(
            "🔍 Search Post",
            placeholder="Enter post title..."
        )

        if search_query:
            display_posts = display_posts[
                display_posts["Post Title"].str.contains(
                    search_query,
                    case=False,
                    na=False
                )
            ]
                    # Content Status
        today = date.today()

        display_posts["Status"] = display_posts["Publish Date"].apply(
            lambda x:
                "Today" if x.date() == today
                else "Upcoming" if x.date() > today
                else "Planned Date Passed"
        )
        display_posts = display_posts.sort_values(
            "Publish Date"
        )

        st.dataframe(
            display_posts.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )
                # Download Content Calendar
        if not display_posts.empty:

            csv_data = display_posts.drop(
                columns=["ID"],
                errors="ignore"
            ).to_csv(index=False).encode("utf-8")

            st.download_button(
                label="📥 Download Content Calendar",
                data=csv_data,
                file_name="MarketPilot_Content_Calendar.csv",
                mime="text/csv"
            )
            
        

            # View individual post
    st.subheader("View Post Details")

    if not display_posts.empty:

            selected_id = st.selectbox(
                "Select a post",
                display_posts["ID"],
                format_func=lambda x: display_posts.loc[
                    display_posts["ID"] == x,
                    "Post Title"
                ].iloc[0]
            )

            selected_post = display_posts[
                display_posts["ID"] == selected_id
            ].iloc[0]

            st.write("**Platform:**", selected_post["Platform"])
            st.write("**Caption:**", selected_post["Caption"])
            st.write("**Hashtags:**", selected_post["Hashtags"])
            st.write("**Publish Date:**", selected_post["Publish Date"])

    else:
            st.info("No posts available for this platform.")
                        
            # Delete post
    if not display_posts.empty:

            if st.button("🗑️ Delete Selected Post"):

                posts = posts[
                    posts["ID"] != selected_id
                ]

                posts.to_csv(file_path, index=False)

                st.success("Post deleted successfully!")

                st.rerun()

    else:

        st.info("No content plans available. Create your first post!")


elif menu == "💾 Saved Campaigns":

    st.title("💾 Saved Campaigns")

    if os.path.exists(CAMPAIGN_FILE):

        saved_data = pd.read_csv(CAMPAIGN_FILE)

        if not saved_data.empty:

            st.subheader("Saved Campaign List")

            st.dataframe(
                saved_data,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("🗑️ Delete Campaign")

            selected_index = st.selectbox(
                "Select Campaign to Delete",
                saved_data.index,
                format_func=lambda x: (
                    f"{saved_data.loc[x, 'Campaign Name']} - "
                    f"{saved_data.loc[x, 'Platform']}"
                )
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this campaign."
            )

            if st.button("🗑️ Delete Selected Campaign"):

                if confirm_delete:

                    saved_data = saved_data.drop(
                        index=selected_index
                    )

                    saved_data.to_csv(
                        CAMPAIGN_FILE,
                        index=False
                    )

                    st.success("Campaign deleted successfully!")

                    st.rerun()

                else:
                    st.warning("Please confirm before deleting.")

        else:
            st.info("No campaigns saved yet.")

    else:
        st.info("No campaigns saved yet.")

elif menu == "⚖️ Campaign Comparison":

    st.title("⚖️ Campaign Comparison")
    st.write("Compare two marketing campaigns.")

    st.info("Demo project: Campaign data is simulated.")
    st.subheader("Upload Campaign CSV")

    uploaded_file = st.file_uploader(
        "Upload campaign data",
        type=["csv"]
    )

    if uploaded_file is not None:
        try:
            uploaded_data = pd.read_csv(uploaded_file, sep=None, engine="python")

            st.success("CSV uploaded successfully!")

            st.subheader("Uploaded Campaign Data")
            st.dataframe(uploaded_data, use_container_width=True)
            required_columns = [
                "Impressions",
                "Clicks",
                "Spend",
                "Conversions",
                "Revenue"
            ]

            if all(col in uploaded_data.columns for col in required_columns):

                uploaded_data["CTR (%)"] = (
                    uploaded_data["Clicks"] /
                    uploaded_data["Impressions"].replace(0, 1) * 100
                )

                uploaded_data["CPC (₹)"] = (
                    uploaded_data["Spend"] /
                    uploaded_data["Clicks"].replace(0, 1)
                )

                uploaded_data["CPA (₹)"] = (
                    uploaded_data["Spend"] /
                    uploaded_data["Conversions"].replace(0, 1)
                )

                uploaded_data["ROAS (x)"] = (
                    uploaded_data["Revenue"] /
                    uploaded_data["Spend"].replace(0, 1)
                )

                st.subheader("📊 Automatic KPI Analysis")
                st.dataframe(uploaded_data, use_container_width=True)

                st.success("KPI analysis completed!")

            else:
                st.warning("CSV must contain all required columns.")
        except Exception as e:
            st.error(f"Unable to read CSV file: {e}")
    st.subheader("Enter Campaign Details")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Campaign A")
        name_a = st.text_input("Campaign A Name", "Campaign A")
        imp_a = st.number_input("A - Impressions", min_value=0, value=10000)
        clicks_a = st.number_input("A - Clicks", min_value=0, value=500)
        spend_a = st.number_input("A - Spend (₹)", min_value=0, value=2500)
        conv_a = st.number_input("A - Conversions", min_value=0, value=25)
        revenue_a = st.number_input("A - Revenue (₹)", min_value=0, value=10000)

    with col2:
        st.markdown("### Campaign B")
        name_b = st.text_input("Campaign B Name", "Campaign B")
        imp_b = st.number_input("B - Impressions", min_value=0, value=12000)
        clicks_b = st.number_input("B - Clicks", min_value=0, value=840)
        spend_b = st.number_input("B - Spend (₹)", min_value=0, value=3360)
        conv_b = st.number_input("B - Conversions", min_value=0, value=56)
        revenue_b = st.number_input("B - Revenue (₹)", min_value=0, value=16800)

    campaign_a = {
        "Impressions": imp_a,
        "Clicks": clicks_a,
        "Spend": spend_a,
        "Conversions": conv_a,
        "Revenue": revenue_a
    }

    campaign_b = {
        "Impressions": imp_b,
        "Clicks": clicks_b,
        "Spend": spend_b,
        "Conversions": conv_b,
        "Revenue": revenue_b
    }

    def calculate_kpis(campaign):
        impressions = campaign["Impressions"]
        clicks = campaign["Clicks"]
        spend = campaign["Spend"]
        conversions = campaign["Conversions"]
        revenue = campaign["Revenue"]

        return {
            "CTR": clicks / impressions * 100 if impressions else 0,
            "CPC": spend / clicks if clicks else 0,
            "CPA": spend / conversions if conversions else 0,
            "ROAS": revenue / spend if spend else 0
        }

    a = calculate_kpis(campaign_a)
    b = calculate_kpis(campaign_b)

    st.subheader("KPI Comparison")

    comparison = pd.DataFrame({
        "Metric": ["CTR (%)", "CPC (₹)", "CPA (₹)", "ROAS (x)"],
        "Campaign A": [a["CTR"], a["CPC"], a["CPA"], a["ROAS"]],
        "Campaign B": [b["CTR"], b["CPC"], b["CPA"], b["ROAS"]]
    })

    st.dataframe(comparison, use_container_width=True)

    st.subheader("Performance Chart")
    st.bar_chart(comparison.set_index("Metric"))

    st.subheader("🏆 Campaign Winner")

    if (
        b["CTR"] > a["CTR"]
        and b["CPC"] < a["CPC"]
        and b["CPA"] < a["CPA"]
        and b["ROAS"] > a["ROAS"]
    ):
        st.success("Campaign B is performing better across all four KPIs!")
    else:
        st.info("Review individual KPIs to identify the stronger campaign.")

elif menu == "📑 Analytics & Reports":

    st.title("📈 Analytics & Reports")
    st.write("Generate your digital marketing performance report.")

    st.subheader("Enter Campaign Results")

    col1, col2 = st.columns(2)

    with col1:
        impressions = st.number_input("Total Impressions", min_value=0, value=10000)
        clicks = st.number_input("Total Clicks", min_value=0, value=500)
        spend = st.number_input("Total Spend (₹)", min_value=0, value=2500)

    with col2:
        conversions = st.number_input("Total Conversions", min_value=0, value=25)
        revenue = st.number_input("Total Revenue (₹)", min_value=0, value=10000)

    ctr = clicks / impressions * 100 if impressions else 0
    cpc = spend / clicks if clicks else 0
    cpa = spend / conversions if conversions else 0
    roas = revenue / spend if spend else 0

    st.subheader("📊 Performance Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("CTR", f"{ctr:.2f}%")
    c2.metric("CPC", f"₹{cpc:.2f}")
    c3.metric("CPA", f"₹{cpa:.2f}")
    c4.metric("ROAS", f"{roas:.2f}x")

    report = pd.DataFrame({
        "Metric": ["Impressions", "Clicks", "Spend", "Conversions",
                   "Revenue", "CTR", "CPC", "CPA", "ROAS"],
        "Value": [impressions, clicks, spend, conversions,
                  revenue, ctr, cpc, cpa, roas]
    })

    st.subheader("Detailed Report")
    st.dataframe(report, use_container_width=True)

    csv_report = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Report",
        data=csv_report,
        file_name="MarketPilot_Report.csv",
        mime="text/csv"
    )

else:
    st.title(menu)
    st.info(
        f"{menu} module will be developed "
        "in the upcoming development stages."
    ) 


