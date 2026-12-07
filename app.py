from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="India GCC Hub | Concept Demo",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS (Override Default Streamlit UI) ---
st.markdown("""
<style>
    /* Dark Theme Base overrides */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0A0D14 !important;
        color: #F1F5F9 !important;
        font-family: 'Inter', sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #0D111A !important;
        border-right: 1px solid #1E293B;
    }
    
    /* Sidebar Navigation */
    .sidebar-brand {
        padding: 20px 10px;
        font-weight: 800;
        font-size: 22px;
        letter-spacing: -0.5px;
        color: #FFFFFF;
    }
    .sidebar-brand span {
        color: #10B981;
    }
    .sidebar-sub {
        font-size: 11px;
        color: #64748B;
        margin-top: -10px;
        margin-bottom: 25px;
    }
    
    /* Custom Grids and Table styling */
    .custom-table-container {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 12px;
        padding: 16px;
    }
    .table-title {
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 15px;
        color: #F8FAFC;
    }
    
    /* UI Badges */
    .badge {
        padding: 2px 8px;
        border-radius: 9999px;
        font-size: 11px;
        font-weight: 600;
        display: inline-block;
    }
    .badge-active { background: rgba(16, 185, 129, 0.15); color: #34D399; }
    .badge-sector { background: rgba(56, 189, 248, 0.15); color: #38BDF8; }

    /* Button Override */
    div.stButton > button:first-child {
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        font-size: 14px !important;
        padding: 8px 16px !important;
    }
    div.stButton > button:first-child:hover {
        background-color: #334155 !important;
        border-color: #64748B !important;
    }
</style>
""", unsafe_allow_html=True)

# --- MOCK DATA ---
@st.cache_data
def load_mock_data():
    gcc_data = pd.DataFrame({
        "Company": ["Acme Corp", "TechFlow", "AutoDrive", "FinServe Global", "HealthPlus", "CloudNet"],
        "Sector": ["Retail", "Software", "Automotive", "Finance", "Healthcare", "Software"],
        "City": ["Bangalore", "Hyderabad", "Pune", "Pune", "Chennai", "Bangalore"],
        "Headcount": [1200, 850, 600, 2100, 450, 3200],
        "Status": ["Active"] * 6
    })
    
    vendor_data = pd.DataFrame({
        "Vendor_Name": ["LegalEdge India", "SpaceMatrix RE", "TalentBridge", "PayrollSync", "GovConsult"],
        "Category": ["Legal & Compliance", "Real Estate", "Recruitment", "EOR/Payroll", "Advisory"],
        "Example_Projects": [45, 120, 300, 85, 30],
        "Avg_Rating": [4.8, 4.6, 4.9, 4.5, 4.7],
        "Status": ["Unverified"] * 5
    })
    return gcc_data, vendor_data

gcc_df, vendor_df = load_mock_data()

# --- SIDEBAR BRANDING & NAV ---
with st.sidebar:
    st.markdown('<div class="sidebar-brand">INDIA <span>GCC</span> HUB</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Concept demo</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    navigation = st.radio(
        "Navigation",
        ["City Shortlist", "Market Intelligence", "Vendor Matchmaker", "Strategy Copilot Demo", "Subsidies & Policies", "Talent Matrix"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")

if navigation != "City Shortlist":
    st.info("Concept demo using fictional GCC records, market figures, and vendor listings.")

# --- APP ROUTING ---

if navigation == "City Shortlist":
    st.title("Compare airport access for GCC locations")
    st.write("Shortlist up to five cities and compare access to airports with scheduled service.")
    access = pd.read_csv(
        Path(__file__).parent / "data" / "city-access.csv", keep_default_na=False
    )
    cities = st.multiselect(
        "Cities to compare",
        access["City"].tolist(),
        default=["Bengaluru", "Hyderabad", "Pune"],
        max_selections=5,
    )
    if cities:
        shortlist = access.set_index("City").loc[cities].reset_index()
        st.dataframe(shortlist.iloc[:, :6], hide_index=True, width="stretch")
        st.download_button(
            "Download comparison CSV",
            data=shortlist.to_csv(index=False),
            file_name="gcc-city-airport-access.csv",
            mime="text/csv",
        )
    else:
        st.info("Select a city to see airport access.")
    st.caption(
        "Distances are straight-line estimates from city reference points. Airport counts include "
        "Indian medium and large airports with scheduled service and an IATA code within 100 km. "
        "Use road travel times, route frequency, and other site criteria for a full comparison."
    )
    source = access.iloc[0]
    st.markdown(
        f"Sources: [OurAirports ({source['Airport source snapshot']})]({source['Airport source URL']})"
        f" · [Natural Earth ({source['City center source snapshot']})]({source['City center source URL']})"
    )

# MARKET INTELLIGENCE
elif "Market Intelligence" in navigation:
    st.markdown("## Market Intelligence")
    st.markdown("Metrics, chart, and registry summarize the same fictional GCC records.")
    
    records, headcount, cities, sectors = st.columns(4)
    records.metric("Sample GCC records", len(gcc_df))
    headcount.metric("Sample headcount", f"{gcc_df['Headcount'].sum():,}")
    cities.metric("Cities in sample", gcc_df["City"].nunique())
    sectors.metric("Sectors in sample", gcc_df["Sector"].nunique())

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns([4, 6])
    
    with col_left:
        st.markdown('<div class="custom-table-container"><div class="table-title">Sample GCC Headcount by City</div>', unsafe_allow_html=True)
        
        fig_city = px.pie(
            gcc_df, 
            names='City', 
            values='Headcount', 
            hole=0.5,
            color_discrete_sequence=['#10B981', '#38BDF8', '#F59E0B', '#6366F1', '#EC4899']
        )
        fig_city.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            legend=dict(font=dict(color="#94A3B8")),
            margin=dict(t=0, b=0, l=0, r=0),
            height=260
        )
        st.plotly_chart(fig_city, width="stretch", config={'displayModeBar': False})
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_right:
        st.markdown('<div class="custom-table-container"><div class="table-title">Sample GCC Registry</div>', unsafe_allow_html=True)
        
        # Flattened HTML to prevent markdown parser from treating it as a code block
        table_html = "<table style='width:100%; border-collapse: collapse; text-align: left; color: #E2E8F0; font-size:14px;'>"
        table_html += "<thead><tr style='border-bottom: 1px solid #1E293B; color: #94A3B8;'><th style='padding: 10px 0;'>Company</th><th>Sector</th><th>GCC City</th><th>Est. Headcount</th><th>Status</th></tr></thead><tbody>"
        for _, row in gcc_df.iterrows():
            table_html += f"<tr style='border-bottom: 1px solid #0F172A;'><td style='padding: 12px 0; font-weight: 600;'>{row['Company']}</td><td><span class='badge badge-sector'>{row['Sector']}</span></td><td>{row['City']}</td><td style='font-family: monospace;'>{row['Headcount']:,}</td><td><span class='badge badge-active'>{row['Status']}</span></td></tr>"
        table_html += "</tbody></table></div>"
        
        st.markdown(table_html, unsafe_allow_html=True)

# ROUTE 2: VENDOR MATCHMAKER
elif "Vendor Matchmaker" in navigation:
    st.markdown("## Sample Service Providers")
    st.markdown("Fictional vendors with sample project counts and ratings. Use the category filter to explore the directory.")
    
    col_filter, col_search = st.columns([1, 2])
    with col_filter:
        selected_category = st.selectbox("Category Group", ["All Categories"] + list(vendor_df["Category"].unique()))
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    vendor_subset = vendor_df if selected_category == "All Categories" else vendor_df[vendor_df["Category"] == selected_category]
    
    st.markdown('<div class="custom-table-container">', unsafe_allow_html=True)
    
    # Flattened HTML to prevent markdown parser from treating it as a code block
    v_table_html = "<table style='width:100%; border-collapse: collapse; text-align: left; color: #E2E8F0; font-size:14px;'>"
    v_table_html += "<thead><tr style='border-bottom: 1px solid #1E293B; color: #94A3B8;'><th style='padding: 10px 0;'>Partner Name</th><th>Focus Category</th><th>Sample Projects</th><th>Sample Rating</th><th>Verification Status</th></tr></thead><tbody>"
    for _, row in vendor_subset.iterrows():
        v_table_html += f"<tr style='border-bottom: 1px solid #0F172A;'><td style='padding: 14px 0; font-weight: 700; color:#FFFFFF;'>{row['Vendor_Name']}</td><td><span class='badge badge-sector'>{row['Category']}</span></td><td style='font-family: monospace; font-weight: 600;'>{row['Example_Projects']} setups</td><td style='color: #F59E0B; font-weight: 600;'>⭐ {row['Avg_Rating']} / 5.0</td><td>{row['Status']}</td></tr>"
    v_table_html += "</tbody></table>"
    
    st.markdown(v_table_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.button("Request information", disabled=True, help="Vendor requests are unavailable in this demo.")

# ROUTE 3: STRATEGY COPILOT DEMO
elif "Strategy Copilot Demo" in navigation:
    st.markdown("## Strategy Copilot Demo")
    st.markdown("This scripted example previews a Copilot interaction. The response is prewritten.")

    if st.button("Show example conversation"):
        with st.chat_message("user"):
            st.write("What should I compare when choosing a city for a GCC?")
        with st.chat_message("assistant"):
            st.write("Compare the availability of relevant roles, office costs, and eligibility for local incentives.")


# ROUTE 4: SUBSIDIES & POLICIES
elif "Subsidies & Policies" in navigation:
    st.markdown("## Subsidies & Policies")
    st.markdown("Planned comparison of state policies, SEZ benefits, and tax reimbursements.")
    st.info("Policy comparison is unavailable in this demo.")

# ROUTE 5: TALENT MATRIX
elif "Talent Matrix" in navigation:
    st.markdown("## Talent Matrix & Benchmarking")
    st.markdown("Planned views for compensation and talent pool availability by city.")
    st.info("Talent analytics are unavailable in this demo.")
