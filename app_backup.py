import json
from pathlib import Path
from datetime import date
import uuid

import streamlit as st
import pandas as pd
import plotly.express as px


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
st.sidebar.caption("Digital Marketing Toolkit")
st.sidebar.divider()

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Campaign Planner",
        "SEO Analyzer",
        "Social Media Planner",
        "Performance Analyzer",
        "Analytics & Reports"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Version 1.0 | Demo Project")

# DASHBOARD
if menu == "Dashboard":

    st.title("Marketing Dashboard")
    st.write("Welcome back! Here's your marketing overview.")
    st.caption("DEMO DATA — For learning and demonstration only.")

    # KPI CARDS
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Campaigns",
        "12",
        "+2"
    )

    col2.metric(
        "Total Impressions",
        "45.2K",
        "+12%"
    )

    col3.metric(
        "Total Clicks",
        "3,240",
        "+8%"
    )

    col4.metric(
        "Conversions",
        "186",
        "+15%"
    )

    st.divider()

    # CHART DATA
    data = pd.DataFrame({
        "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "Clicks": [320, 450, 390, 520, 610, 550, 700],
        "Impressions": [4200, 5100, 4800, 6200, 7100, 6800, 8200]
    })

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Campaign Performance")

        fig = px.line(
            data,
            x="Day",
            y="Clicks",
            markers=True,
            title="Weekly Clicks"
        )

        fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=10, r=10, t=50, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Traffic Sources")

        traffic = pd.DataFrame({
            "Source": ["Organic Search", "Paid Search",
                       "Social Media", "Direct"],
            "Visitors": [420, 300, 250, 180]
        })

        fig2 = px.pie(
            traffic,
            names="Source",
            values="Visitors",
            hole=0.55,
            title="Website Traffic Distribution"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # CAMPAIGN TABLE
    st.subheader("Recent Campaigns")

    campaigns = pd.DataFrame({
        "Campaign": [
            "Google Search Campaign",
            "Instagram Awareness",
            "SEO Content Campaign",
            "Facebook Lead Campaign"
        ],
        "Platform": [
            "Google Ads",
            "Instagram",
            "Google Search",
            "Facebook"
        ],
        "Status": [
            "Demo",
            "Demo",
            "Demo",
            "Demo"
        ]
    })

    st.dataframe(
        campaigns,
        use_container_width=True,
        hide_index=True
    )


elif menu == "Campaign Planner":

    st.title("🎯 Campaign Planner")
    st.write("Create and manage your marketing campaigns.")

    st.info("Demo planner only. No actual ads will be launched.")

    # Create data folder
    data_folder = Path("data")
    data_folder.mkdir(exist_ok=True)

    file_path = data_folder / "campaigns.csv"

    # Load existing campaigns
    if file_path.exists():
        campaigns = pd.read_csv(file_path)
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
            ["Google Ads", "Meta Ads"]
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

    if not campaigns.empty:

        st.dataframe(
            campaigns.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        selected_id = st.selectbox(
            "Select campaign to delete",
            campaigns["ID"],
            format_func=lambda x: campaigns.loc[
                campaigns["ID"] == x,
                "Campaign Name"
            ].iloc[0]
        )

        if st.button("Delete Selected Campaign"):
            campaigns = campaigns[
                campaigns["ID"] != selected_id
            ]

            campaigns.to_csv(file_path, index=False)

            st.success("Campaign deleted!")
            st.rerun()

    else:
        st.info("No campaigns created yet.")

elif menu == "SEO Analyzer":

    st.title("🔍 SEO Analyzer")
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


elif menu == "Social Media Planner":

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

    if not posts.empty:

        display_posts = posts.sort_values(
            "Publish Date"
        )

        st.dataframe(
            display_posts.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        # View individual post
        st.subheader("View Post Details")

        selected_id = st.selectbox(
            "Select a post",
            posts["ID"],
            format_func=lambda x: posts.loc[
                posts["ID"] == x,
                "Post Title"
            ].iloc[0]
        )

        selected_post = posts[
            posts["ID"] == selected_id
        ].iloc[0]

        st.write("**Platform:**", selected_post["Platform"])
        st.write("**Caption:**", selected_post["Caption"])
        st.write("**Hashtags:**", selected_post["Hashtags"])
        st.write("**Publish Date:**", selected_post["Publish Date"])

        # Delete post
        if st.button("Delete Selected Post"):

            posts = posts[
                posts["ID"] != selected_id
            ]

            posts.to_csv(file_path, index=False)

            st.success("Post deleted successfully!")

            st.rerun()

    else:

        st.info("No content plans available. Create your first post!")

else:
    st.title(menu)
    st.info(
        f"{menu} module will be developed "
        "in the upcoming development stages."
    )
