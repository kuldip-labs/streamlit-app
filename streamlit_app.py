from datetime import date, timedelta

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Northstar | Admin",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="expanded",
)

PLAN_PRICES = {"Starter": 29, "Growth": 79, "Business": 199}
PERIOD_DAYS = {
    "Last 7 days": 7,
    "Last 30 days": 30,
    "Last 90 days": 90,
    "Last 12 months": 365,
}


def seed_users() -> list[dict[str, object]]:
    today = date.today()
    records = [
        ("Olivia Chen", "olivia.chen@example.com", "Business", "Active", 2),
        ("Noah Williams", "noah.williams@example.com", "Growth", "Active", 4),
        ("Amara Okafor", "amara.okafor@example.com", "Growth", "Invited", 6),
        ("Liam Patel", "liam.patel@example.com", "Starter", "Active", 8),
        ("Sofia Garcia", "sofia.garcia@example.com", "Business", "Active", 12),
        ("Ethan Kim", "ethan.kim@example.com", "Starter", "Suspended", 17),
        ("Maya Johnson", "maya.johnson@example.com", "Growth", "Active", 21),
        ("Lucas Brown", "lucas.brown@example.com", "Starter", "Active", 34),
        ("Zara Ahmed", "zara.ahmed@example.com", "Business", "Active", 48),
        ("Theo Martin", "theo.martin@example.com", "Growth", "Invited", 62),
        ("Isla Thompson", "isla.thompson@example.com", "Starter", "Active", 85),
        ("Mateo Silva", "mateo.silva@example.com", "Growth", "Active", 110),
    ]
    return [
        {
            "ID": f"NS-{index:04}",
            "Name": name,
            "Email": email,
            "Plan": plan,
            "Status": status,
            "Joined": (today - timedelta(days=days_ago)).isoformat(),
            "MRR": PLAN_PRICES[plan] if status == "Active" else 0,
        }
        for index, (name, email, plan, status, days_ago) in enumerate(records, start=1)
    ]


def build_revenue_history() -> pd.DataFrame:
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=365, freq="D")
    days = range(len(dates))
    return pd.DataFrame(
        {
            "Date": dates,
            "Revenue": [820 + day * 3.2 + (day % 9) * 18 for day in days],
            "New users": [3 + (day * 7 % 8) + int(day % 13 == 0) for day in days],
        }
    )


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp { background: #f5f7fb; color: #172033; }
        [data-testid="stSidebar"] { background: #111827; }
        [data-testid="stSidebar"] * { color: #e5e7eb; }
        [data-testid="stSidebar"] [data-testid="stRadio"] label { padding: .35rem 0; }
        .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
        [data-testid="stMetric"] {
            background: #ffffff; border: 1px solid #e8edf5; border-radius: 12px;
            padding: 18px 20px; box-shadow: 0 2px 8px rgba(20, 33, 61, .03);
        }
        [data-testid="stMetricLabel"] p { color: #68758a; font-size: .88rem; }
        [data-testid="stMetricValue"] { color: #172033; }
        .eyebrow { color: #68758a; font-size: .9rem; margin-bottom: .2rem; }
        .section-note { color: #68758a; font-size: .88rem; }
        .brand-mark {
            background: #4f7cff; color: white; width: 34px; height: 34px;
            border-radius: 10px; display: inline-flex; align-items: center;
            justify-content: center; font-weight: 800; margin-right: 9px;
        }
        div[data-testid="stDownloadButton"] button {
            border-color: #dce4f0; border-radius: 8px; color: #27364b;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str, subtitle: str) -> None:
    st.markdown('<p class="eyebrow">NORTHSTAR / ADMIN</p>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="section-note">{subtitle}</p>', unsafe_allow_html=True)


def main() -> None:
    apply_styles()
    st.session_state.setdefault("users", seed_users())
    users = st.session_state["users"]
    user_df = pd.DataFrame(users)
    history = build_revenue_history()

    with st.sidebar:
        st.markdown(
            '<div style="font-size:1.15rem;font-weight:700;margin:4px 0 28px">'
            '<span class="brand-mark">N</span>northstar</div>',
            unsafe_allow_html=True,
        )
        st.caption("WORKSPACE")
        page = st.radio(
            "Workspace",
            ["Overview", "Users", "Reports"],
            label_visibility="collapsed",
        )
        st.markdown("---")
        period = st.selectbox("Reporting period", list(PERIOD_DAYS), index=1)
        st.markdown("---")
        st.caption("DEMO WORKSPACE")
        st.caption("Dashboard values are sample data.")

    if page == "Overview":
        render_overview(user_df, history, period)
    elif page == "Users":
        render_users(user_df)
    else:
        render_reports(user_df, history, period)


def render_overview(
    users: pd.DataFrame, history: pd.DataFrame, period: str
) -> None:
    render_header("Overview", "A clear view of your workspace performance.")
    active_users = int((users["Status"] == "Active").sum())
    new_users = int(
        (pd.to_datetime(users["Joined"]) >= pd.Timestamp.today().normalize() - pd.Timedelta(days=30)).sum()
    )
    monthly_revenue = int(users.loc[users["Status"] == "Active", "MRR"].sum())
    visible_history = history.tail(PERIOD_DAYS[period])

    metrics = st.columns(4)
    metrics[0].metric("Active users", f"{active_users:,}", "+8.2%")
    metrics[1].metric("New users", f"{new_users:,}", "+12.5%")
    metrics[2].metric("Monthly revenue", f"${monthly_revenue:,}", "+6.4%")
    metrics[3].metric("Service uptime", "99.98%", "+0.02%")

    st.write("")
    chart_col, plan_col = st.columns([1.8, 1])
    with chart_col:
        st.subheader("Revenue trend")
        st.caption(f"Daily sample revenue · {period.lower()}")
        st.area_chart(
            visible_history.set_index("Date")["Revenue"],
            color="#4f7cff",
            height=300,
        )
    with plan_col:
        st.subheader("Customers by plan")
        st.caption("Current subscriber mix")
        plan_counts = (
            users.loc[users["Status"] == "Active", "Plan"]
            .value_counts()
            .reindex(["Starter", "Growth", "Business"], fill_value=0)
            .rename("Customers")
        )
        st.bar_chart(plan_counts, horizontal=True, color="#6e91ff", height=300)

    st.write("")
    left, right = st.columns([1.5, 1])
    with left:
        st.subheader("Recently joined")
        recent = users.sort_values("Joined", ascending=False).head(6)
        st.dataframe(
            recent[["Name", "Email", "Plan", "Status", "Joined"]],
            hide_index=True,
            width="stretch",
        )
    with right:
        st.subheader("Workspace activity")
        activity = [
            ("Invitation sent", "Amara Okafor was invited to the workspace", "12 min ago"),
            ("Plan upgraded", "Olivia Chen moved to Business", "1 hr ago"),
            ("User invited", "An invitation was sent to team@example.com", "3 hrs ago"),
            ("Payment received", "Monthly subscription payment processed", "Yesterday"),
        ]
        for title, detail, timestamp in activity:
            st.markdown(f"**{title}** · <span class='section-note'>{timestamp}</span>", unsafe_allow_html=True)
            st.caption(detail)
            st.markdown("---")


def render_users(users: pd.DataFrame) -> None:
    render_header("Users", "Manage workspace members and subscription access.")
    st.write("")
    with st.expander("＋  Add a user", expanded=False):
        with st.form("add_user_form", clear_on_submit=True):
            name_col, email_col = st.columns(2)
            name = name_col.text_input("Full name")
            email = email_col.text_input("Email address")
            plan_col, status_col = st.columns(2)
            plan = plan_col.selectbox("Plan", list(PLAN_PRICES))
            status = status_col.selectbox("Status", ["Active", "Invited", "Suspended"])
            submitted = st.form_submit_button("Add user", type="primary")
        if submitted:
            normalized_email = email.strip().casefold()
            existing_emails = {str(user["Email"]).casefold() for user in st.session_state["users"]}
            if not name.strip() or not normalized_email:
                st.error("Enter a name and email address to add a user.")
            elif "@" not in normalized_email:
                st.error("Enter a valid email address.")
            elif normalized_email in existing_emails:
                st.error("A user with that email address already exists.")
            else:
                new_user = {
                    "ID": f"NS-{len(st.session_state['users']) + 1:04}",
                    "Name": name.strip(),
                    "Email": email.strip(),
                    "Plan": plan,
                    "Status": status,
                    "Joined": date.today().isoformat(),
                    "MRR": PLAN_PRICES[plan] if status == "Active" else 0,
                }
                st.session_state["users"].append(new_user)
                st.success(f"Added {name.strip()} to the workspace.")
                st.rerun()

    controls = st.columns([2, 1, 1])
    search = controls[0].text_input("Search users", placeholder="Name or email")
    status_filter = controls[1].selectbox(
        "Status", ["All statuses", "Active", "Invited", "Suspended"]
    )
    plan_filter = controls[2].selectbox(
        "Plan", ["All plans", "Starter", "Growth", "Business"]
    )
    filtered = users.copy()
    if search.strip():
        match = filtered["Name"].str.contains(search.strip(), case=False, na=False) | filtered[
            "Email"
        ].str.contains(search.strip(), case=False, na=False)
        filtered = filtered[match]
    if status_filter != "All statuses":
        filtered = filtered[filtered["Status"] == status_filter]
    if plan_filter != "All plans":
        filtered = filtered[filtered["Plan"] == plan_filter]

    st.caption(f"{len(filtered)} of {len(users)} members")
    st.dataframe(
        filtered[["ID", "Name", "Email", "Plan", "Status", "Joined", "MRR"]],
        hide_index=True,
        width="stretch",
        column_config={
            "MRR": st.column_config.NumberColumn("MRR", format="$%d"),
        },
    )
    st.download_button(
        "Download user list",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="northstar-users.csv",
        mime="text/csv",
    )


def render_reports(users: pd.DataFrame, history: pd.DataFrame, period: str) -> None:
    render_header("Reports", "Explore revenue and customer activity over time.")
    days = PERIOD_DAYS[period]
    report_history = history.tail(days)
    metric = st.selectbox("Chart metric", ["Revenue", "New users"])
    chart_value = report_history[metric]
    total = int(chart_value.sum())
    average = int(chart_value.mean())
    highest = int(chart_value.max())

    summary = st.columns(3)
    summary[0].metric(f"Total {metric.lower()}", f"${total:,}" if metric == "Revenue" else f"{total:,}")
    summary[1].metric(f"Daily average", f"${average:,}" if metric == "Revenue" else f"{average:,}")
    summary[2].metric(f"Daily high", f"${highest:,}" if metric == "Revenue" else f"{highest:,}")
    st.subheader(f"{metric} · {period}")
    st.area_chart(
        report_history.set_index("Date")[metric],
        color="#4f7cff",
        height=360,
    )

    st.subheader("Subscriber breakdown")
    active = users[users["Status"] == "Active"]
    breakdown = active.groupby("Plan").agg(
        Subscribers=("ID", "count"),
        Monthly_revenue=("MRR", "sum"),
    )
    breakdown = breakdown.reindex(["Starter", "Growth", "Business"], fill_value=0)
    st.dataframe(
        breakdown,
        width="stretch",
        column_config={
            "Monthly_revenue": st.column_config.NumberColumn("Monthly revenue", format="$%d"),
        },
    )
    st.download_button(
        "Download report data",
        data=report_history.to_csv(index=False).encode("utf-8"),
        file_name="northstar-report.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
