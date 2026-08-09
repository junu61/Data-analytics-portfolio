import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
import requests
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu   #  new import

# -----------------------------
# Constants
# -----------------------------
API_KEY = "AIzaSyCvZEmmIdmtoXmwWj-XZZPYtZgOOS5f9ik"
PAGESPEED_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# -----------------------------
# Database connection
# -----------------------------
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Bristol123",
            database="Accessibility_Dashboard"
        )
        return conn
    except Error as e:
        st.error(f"Error connecting to database: {e}")
        return None

conn = get_db_connection()
if conn is None:
    st.stop()

# -----------------------------
# Load latest category scores
# -----------------------------
def load_category_scores():
    conn = get_db_connection()
    if conn is None:
        return None
    query = """
    SELECT 
        u.uni_id,
        u.uni_name AS University,
        u.uni_url AS URL,
        c.categories AS Category,
        IFNULL(MAX(cs.score_percentage), 0) AS Score
    FROM University u
    LEFT JOIN Lighthouse_run lr 
        ON lr.uni_id = u.uni_id
    LEFT JOIN category_score cs 
        ON cs.run_id = lr.run_id
    LEFT JOIN categories c 
        ON c.category_id = cs.category_id
    WHERE lr.run_date = (
        SELECT MAX(lr2.run_date) 
        FROM Lighthouse_run lr2 
        WHERE lr2.uni_id = u.uni_id
    )
    GROUP BY u.uni_id, u.uni_name, u.uni_url, c.categories
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# -----------------------------
# Load WCAG audit results
# -----------------------------
def load_wcag_results():
    conn = get_db_connection()
    if conn is None:
        return None
    query = """
    SELECT 
        u.uni_name AS University,
        w.wcag_principle AS Principle,
        COUNT(*) AS Failures
    FROM Audit_result ar
    JOIN Lighthouse_run lr ON ar.run_id = lr.run_id
    JOIN University u ON lr.uni_id = u.uni_id
    JOIN Wcag_mapping wm ON ar.audit_id = wm.audit_id
    JOIN Wcag w ON wm.wcag_id = w.wcag_id
    WHERE lr.run_date = (
        SELECT MAX(lr2.run_date)
        FROM Lighthouse_run lr2
        WHERE lr2.uni_id = u.uni_id
    )
    GROUP BY u.uni_name, w.wcag_principle
    ORDER BY u.uni_name
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# -----------------------------
# Run Lighthouse audit via API
# -----------------------------
def run_audit(url: str) -> dict:
    params = {
        "url": url,
        "strategy": "desktop",
        "category": ["ACCESSIBILITY", "PERFORMANCE", "BEST_PRACTICES", "SEO"],
        "key": API_KEY
    }
    try:
        response = requests.get(PAGESPEED_ENDPOINT, params=params, timeout=40)
        data = response.json()
    except Exception as e:
        return {"error": str(e)}

    if "lighthouseResult" not in data:
        return {"error": data.get("error", {}).get("message", "Unknown error")}

    lhr = data["lighthouseResult"]
    categories = lhr["categories"]
    audits = lhr["audits"]

    accessibility_refs = categories["accessibility"]["auditRefs"]
    accessibility_audits = []
    for ref in accessibility_refs:
        audit_id = ref["id"]
        audit = audits.get(audit_id)
        if audit:
            accessibility_audits.append({
                "id": audit_id,
                "title": audit.get("title"),
                "description": audit.get("description"),
                "score": audit.get("score")
            })

    return {
        "scores": {
            "Accessibility": categories["accessibility"]["score"] * 100,
            "Performance": categories["performance"]["score"] * 100,
            "best_practices": categories["best-practices"]["score"] * 100,
            "SEO": categories["seo"]["score"] * 100
        },
        "audits": audits,
        "accessibility_audits": accessibility_audits,
        "raw_lighthouse": lhr
    }

# -----------------------------
# Save Lighthouse run + failed audits
# -----------------------------
def save_lighthouse_run(uni_name, uni_url, scores, audits):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Insert university if new
        cursor.execute("""
            INSERT INTO University (uni_name, uni_url)
            VALUES (%s,%s)
            ON DUPLICATE KEY UPDATE uni_url=VALUES(uni_url)
        """, (uni_name, uni_url))

        cursor.execute("SELECT uni_id FROM University WHERE uni_url=%s", (uni_url,))
        uni_id = cursor.fetchone()[0]

        # Create Lighthouse run
        cursor.execute("""
            INSERT INTO Lighthouse_run (uni_id)
            VALUES (%s)
        """, (uni_id,))
        run_id = cursor.lastrowid


        # -----------------------------
        # Save category scores
        # -----------------------------
        for category, score in scores.items():

            cursor.execute(
                "SELECT category_id FROM categories WHERE categories=%s",
                (category,)
            )

            result = cursor.fetchone()

            if result:
                category_id = result[0]

                cursor.execute("""
                    INSERT INTO category_score (run_id, category_id, score_percentage)
                    VALUES (%s,%s,%s)
                """, (run_id, category_id, score))


        # -----------------------------
        # Save failed audits + WCAG mapping
        # -----------------------------
        for audit in audits:

            if audit["score"] == 0:

                audit_key = audit["id"]
                audit_title = audit["title"].lower()

                # Insert audit result
                cursor.execute("""
                    INSERT INTO Audit_result (run_id, audits)
                    VALUES (%s,%s)
                """, (run_id, audit_key))

                audit_id = cursor.lastrowid


                # -----------------------------
                # WCAG Principle Mapping
                # -----------------------------
                #audit_key = audit["id"]

                wcag_id = None

                if "color-contrast" in audit_key or "image-alt" in audit_key:
                    wcag_id = 1   # Perceivable

                elif "tabindex" in audit_key or "tap-target" in audit_key:
                    wcag_id = 2   # Operable

                elif "label" in audit_key or "link-name" in audit_key:
                    wcag_id = 3   # Understandable

                elif "aria" in audit_key or "role" in audit_key:
                    wcag_id = 4   # Robust
                                # Insert WCAG mapping
                if wcag_id:
                    cursor.execute("""
                        INSERT INTO Wcag_mapping (audit_id, wcag_id)
                        VALUES (%s,%s)
                    """, (audit_id, wcag_id))


        conn.commit()

        return True

    except Exception as e:

        conn.rollback()
        print("Database Error:", e)
        return False

    finally:

        cursor.close()
        conn.close()

def delete_university(conn, uni_id):
    cur = conn.cursor()
    # Find all runs for this university
    cur.execute("SELECT run_id FROM Lighthouse_run WHERE uni_id=%s", (uni_id,))
    runs = cur.fetchall()
    for (run_id,) in runs:
        # Delete WCAG mappings for audits in this run
        cur.execute("DELETE FROM Wcag_mapping WHERE audit_id IN (SELECT audit_id FROM Audit_result WHERE run_id=%s)", (run_id,))
        # Delete audits
        cur.execute("DELETE FROM Audit_result WHERE run_id=%s", (run_id,))
        # Delete category scores
        cur.execute("DELETE FROM category_score WHERE run_id=%s", (run_id,))
        # Delete the run
        cur.execute("DELETE FROM Lighthouse_run WHERE run_id=%s", (run_id,))
    # Delete the university itself
    cur.execute("DELETE FROM University WHERE uni_id=%s", (uni_id,))
    conn.commit()

# -----------------------------
# Edit university details
# -----------------------------
def edit_university(conn, uni_id, new_name, new_url):
    try:
        cur = conn.cursor()
        cur.execute("""
            UPDATE University
            SET uni_name=%s, uni_url=%s
            WHERE uni_id=%s
        """, (new_name, new_url, uni_id))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Database Error: {e}")
        return False

# -----------------------------
# Delete a single category for a university
# -----------------------------
def delete_category_for_uni(conn, uni_id, category_name):
    # Get category_id
    cur = conn.cursor()
    cur.execute("SELECT category_id FROM categories WHERE categories=%s", (category_name,))
    result = cur.fetchone()
    if not result:
        st.error(f"Category '{category_name}' not found.")
        return
    category_id = result[0]

    # Get the latest run_id for this university
    cur.execute("SELECT MAX(run_id) FROM Lighthouse_run WHERE uni_id=%s", (uni_id,))
    run_id = cur.fetchone()[0]
    if run_id is None:
        st.warning("No runs found for this university.")
        return

    # Delete the specific category score for that run
    cur.execute("DELETE FROM category_score WHERE run_id=%s AND category_id=%s", (run_id, category_id))
    conn.commit()
    st.success(f"Deleted {category_name} score for university.")

# -----------------------------
# Streamlit page setup
# -----------------------------
st.set_page_config(page_title="Accessibility Dashboard", layout="wide")
if "page" not in st.session_state:
    st.session_state.page = "Dashboard Overview"
if "audit_result" not in st.session_state:
    st.session_state.audit_result = None

# -----------------------------
# Sidebar navigation using streamlit-option-menu
# -----------------------------
with st.sidebar:
    selected = option_menu(
        menu_title="Navigation",
        options=[
            "Dashboard Overview",
            "Run Lighthouse Scan",
            "Category Results",
            "WCAG Criteria Breakdown",
            "Reports & Export",
            "About & Methodology"
        ],
        icons=[
            "bar-chart-fill",    # Dashboard
            "play-fill",         # Run scan
            "table",             # Category Results
            "grid",              # WCAG
            "file-text-fill",    # Reports
            "info-circle-fill"   # About
        ],
        menu_icon="cast",
        default_index=[
            "Dashboard Overview",
            "Run Lighthouse Scan",
            "Category Results",
            "WCAG Criteria Breakdown",
            "Reports & Export",
            "About & Methodology"
        ].index(st.session_state.page),
        orientation="vertical",
        styles={
            "container": {"padding": "0!important"},
            "icon": {"color": "#f0f2f6", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "0px",
                "--hover-color": "#2c3e50",
            },
            "nav-link-selected": {"background-color": "#0066cc"},
        }
    )

if selected != st.session_state.page:
    st.session_state.page = selected
    st.rerun()

st.sidebar.markdown(f"---\n**Current page:** {st.session_state.page}")
page = st.session_state.page

# Load data
df_scores = load_category_scores()
df_wcag = load_wcag_results()
if df_scores is None or df_scores.empty:
    st.error("No category score data found.")
    st.stop()

# -----------------------------
# Dashboard Overview
# -----------------------------
if page == "Dashboard Overview":
    st.header("Dashboard Overview")
    category_list = df_scores["Category"].unique().tolist()
    selected_category = st.selectbox("Select Category for Top/Bottom 10", category_list)
    df_cat = df_scores[df_scores["Category"] == selected_category].copy()
    df_cat["Score"] = pd.to_numeric(df_cat["Score"], errors="coerce").fillna(0)
    df_cat_sorted_top = df_cat.sort_values("Score", ascending=False).head(10)
    df_cat_sorted_bottom = df_cat.sort_values("Score", ascending=True).head(10)
    st.subheader(f"Top 10 Universities ({selected_category})")
    fig_top = px.bar(df_cat_sorted_top, x="University", y="Score", color="Score", labels={"Score": f"{selected_category} Score (%)"})
    st.plotly_chart(fig_top, use_container_width=True)
    st.subheader(f"Bottom 10 Universities ({selected_category})")
    fig_bottom = px.bar(df_cat_sorted_bottom, x="University", y="Score", color="Score", labels={"Score": f"{selected_category} Score (%)"})
    st.plotly_chart(fig_bottom, use_container_width=True)

# -----------------------------
# Run Lighthouse Scan
# -----------------------------
elif page == "Run Lighthouse Scan":
    st.header("Run Lighthouse Scan")
    url_name = st.text_input("Website Name", placeholder="University of something")
    url = st.text_input("Website URL", placeholder="https://example.com")
    run = st.button("Run Lighthouse Analysis")
    if run:
        if not url.startswith("http"):
            st.error("Please enter a valid URL starting with https://")
        elif url_name.strip() == "":
            st.error("Please enter a website name")
        else:
            with st.spinner("Running Lighthouse audit..."):
                result = run_audit(url)
            if "error" in result:
                st.error(result["error"])
            else:
                st.success("Audit completed successfully")
                saved = save_lighthouse_run(url_name, url, result["scores"], result["accessibility_audits"])
                if saved:
                    st.success("Audit stored successfully in database")
                else:
                    st.error("Database error while saving audit")
                st.session_state.audit_result = result
    if st.session_state.audit_result:
        scores = st.session_state.audit_result["scores"]
        categories = list(scores.keys())
        values = list(scores.values())
        colors = ["green" if s>=90 else "yellow" if s>=70 else "orange" if s>=50 else "red" for s in values]
        fig = go.Figure(go.Bar(x=categories, y=values, marker_color=colors, text=[f"{int(s)}%" for s in values], textposition="outside"))
        fig.update_layout(yaxis_range=[0, 100], title="Lighthouse Scores", height=400)
        st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Category Results
# -----------------------------
elif page == "Category Results":
    st.header("Category Results")

    category_list = ["All Categories"] + df_scores["Category"].unique().tolist()
    selected_category = st.selectbox("Select Category", category_list)

    all_universities = df_scores["University"].unique().tolist()
    selected_unis = st.multiselect(
        "Select Universities",
        options=["All Universities"] + all_universities,
        default=["All Universities"]
    )
    if "All Universities" in selected_unis:
        selected_unis = all_universities

    df_filtered = df_scores[df_scores["University"].isin(selected_unis)].copy()
    df_filtered["Score"] = pd.to_numeric(df_filtered["Score"], errors="coerce").fillna(0)

    # Manage Universities / Categories
    st.subheader("Manage Universities / Categories")
    for uni in selected_unis:
        cur = conn.cursor()
        cur.execute("SELECT uni_id, uni_url FROM University WHERE uni_name=%s", (uni,))
        row = cur.fetchone()
        if row:
            uni_id, uni_url = row
            with st.expander(f"Manage {uni}"):
                col1, col2, col3 = st.columns([3, 2, 2])

                # Edit university
                new_name = col1.text_input("Edit Name", value=uni, key=f"edit_name_{uni_id}")
                new_url = col1.text_input("Edit URL", value=uni_url, key=f"edit_url_{uni_id}")
                if col1.button("Save Changes", key=f"save_{uni_id}"):
                    edit_university(conn, uni_id, new_name, new_url)
                    st.success(f"Updated {uni}")
                    st.rerun()

                # Delete entire university
                if col2.button("Delete University", key=f"delete_uni_{uni_id}"):
                    delete_university(conn, uni_id)
                    st.success(f"Deleted {uni}")
                    st.rerun()

                # Delete single category
                if selected_category != "All Categories":
                    if col3.button(f"Delete '{selected_category}'", key=f"delete_cat_{uni_id}"):
                        delete_category_for_uni(conn, uni_id, selected_category)
                        st.success(f"Deleted category '{selected_category}' for {uni}")
                        st.rerun()

    # Visualizations
    if selected_category != "All Categories":
        st.subheader(f"{selected_category} Scores")
        df_cat = df_filtered[df_filtered["Category"] == selected_category].copy().sort_values("Score", ascending=False)
        fig_bar = px.bar(
            df_cat,
            x="Score",
            y="University",
            orientation="h",
            text="Score",
            labels={"Score": f"{selected_category} Score (%)"},
            color="Score",
            color_continuous_scale="Viridis"
        )
        fig_bar.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.subheader("Selected Universities × All Categories Heatmap")
        heatmap_data = df_filtered.pivot_table(index="University", columns="Category", values="Score", fill_value=0)
        height = max(400, len(heatmap_data) * 25)
        fig_heatmap = px.imshow(
            heatmap_data,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Viridis",
            labels=dict(x="Category", y="University", color="Score (%)")
        )
        fig_heatmap.update_layout(yaxis=dict(autorange="reversed"), height=height, margin=dict(l=200))
        st.plotly_chart(fig_heatmap, use_container_width=True)

# -----------------------------
# WCAG Criteria Breakdown
# -----------------------------
elif page == "WCAG Criteria Breakdown":
    st.header("WCAG Criteria Breakdown")
    if df_wcag is None or df_wcag.empty:
        st.info("No WCAG fail data found.")
    else:
        all_unis = df_wcag["University"].unique().tolist()
        selected_unis = st.multiselect("Select Universities", options=["All Universities"] + all_unis, default=["All Universities"])
        if "All Universities" in selected_unis:
            selected_unis = all_unis
        df_filtered = df_wcag[df_wcag["University"].isin(selected_unis)]
        df_wcag_summary = df_filtered.groupby("Principle")["Failures"].sum().reset_index()
        st.subheader("WCAG Failures by Principle")
        fig = px.bar(df_wcag_summary, x="Principle", y="Failures", color="Principle", text="Failures", color_discrete_sequence=["#636EFA","#EF553B","#00CC96","#AB63FA"])
        fig.update_layout(yaxis_range=[0, df_wcag_summary["Failures"].max() + 2])
        st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Reports & Export
# -----------------------------
elif page == "Reports & Export":
    st.header("Reports & Export")
    if st.session_state.audit_result is None:
        st.info("Run a Lighthouse scan first.")
    else:
        audits = st.session_state.audit_result.get("accessibility_audits", [])
        if not audits:
            st.success("No accessibility issues detected.")
        else:
            show_all = st.checkbox("Show all audits", value=False)
            for a in audits:
                if show_all or a["score"] != 1:
                    status = "PASS" if a["score"] == 1 else "FAIL"
                    with st.expander(f"{a['title']} ({status})"):
                        st.markdown(f"**Audit ID:** `{a['id']}`")
                        st.markdown(a["description"])

# -----------------------------
# About & Methodology
# -----------------------------
elif page == "About & Methodology":
    st.header("About & Methodology")
    
    # Add Bootstrap Icons CSS (if not already present; option_menu may already load it)
    st.markdown("""
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-info-circle-fill" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>Purpose of This Dashboard</strong>
    </div>
    This dashboard evaluates the accessibility of university websites using Google Lighthouse - an automated tool that audits web pages against WCAG 2.1 criteria.  
    It is designed to help stakeholders:
    - Quickly compare accessibility performance across multiple institutions
    - Identify the most common technical barriers
    - Prioritise remediation efforts using WCAG principle‑level insights
    - Test any URL in real time and view its accessibility score and failed audits
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-gear-wide-connected" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>How to Use the Dashboard</strong>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 1. Dashboard Overview
    - Select a category (Accessibility, Performance, Best Practices, SEO) from the dropdown.
    - View the **top 10** and **bottom 10** universities for that category.
    - Use the interactive bar charts to quickly spot leaders and laggards.
    
    ### 2. Run Lighthouse Scan
    - Enter a website name and URL (e.g., `https://www.example.ac.uk`).
    - Click **Run Lighthouse Analysis** – the dashboard calls the Google PageSpeed Insights API.
    - See the four category scores (Accessibility, Performance, Best Practices, SEO) displayed as a bar chart.
    - All failed accessibility audits are automatically saved to the database and mapped to WCAG principles.
    
    ### 3. Category Results
    - **Filter** by category (or choose “All Categories” to see a heatmap).
    - **Select universities** from the multiselect list.
    - The heatmap shows all four scores at once – darker colours indicate higher scores.
    - **Manage universities**: expand any university to edit its name/URL or delete it (this also removes all associated audit data).
    - **Delete a single category score** for a university (if you want to correct a bad run).
    
    ### 4. WCAG Criteria Breakdown
    - View a bar chart of failed audits grouped by the four WCAG principles: **Perceivable**, **Operable**, **Understandable**, **Robust**.
    - Filter by individual universities to see where their failures concentrate.
    - This view helps you understand **which user groups** are most affected by accessibility issues.
    
    ### 5. Reports & Export
    - After running a live scan, this module displays the detailed accessibility audit list.
    - Toggle “Show all audits” to see passed audits as well.
    - Expand any audit to read its plain‑English description and audit ID.
    """)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-eye-fill" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>Understanding WCAG and the POUR Principles</strong>
    </div>
    The  Web Content Accessibility Guidelines (WCAG)  define four high‑level principles that make web content accessible to everyone:
    
    - **Perceivable** – Information and user interface components must be presentable to users in ways they can perceive.  
      *Examples:* text alternatives for images, sufficient colour contrast, proper heading structure.
    
    - **Operable** – User interface components and navigation must be operable.  
      *Examples:* keyboard‑accessible controls, enough time to read content, no content that causes seizures.
    
    - **Understandable** – Information and the operation of the user interface must be understandable.  
      *Examples:* readable text, predictable navigation, input assistance (labels, error messages).
    
    - **Robust** – Content must be robust enough to be interpreted reliably by a wide variety of user agents, including assistive technologies.  
      *Examples:* valid HTML, proper ARIA roles and attributes.
    
    The dashboard maps each Lighthouse failure to one of these four principles, giving you a strategic view of your accessibility challenges.
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-exclamation-triangle-fill" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>Important Limitations of Automated Testing</strong>
    </div>
    While Lighthouse is a powerful tool, it detects only machine‑evaluable issues – approximately 30–40% of all WCAG criteria.  
    It cannot assess:
    - Whether alternative text is meaningful (only checks that it exists)
    - Logical reading order or cognitive load
    - Keyboard trap behaviour
    - Colour combinations that are still readable despite failing the ratio check in some contexts
    
    A perfect Lighthouse score does not guarantee a fully accessible website.
    Manual testing with assistive technologies (screen readers, keyboard‑only navigation) and user testing with people with disabilities remains essential.
    
    This dashboard is designed as a triage and benchmarking tool  – it helps you find the most common, high‑impact issues and track improvements over time.
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-database-fill" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>Data Source & Methodology</strong>
    </div>
    - All data was collected using the  Google PageSpeed Insights API (Lighthouse v5).
    - 30 London‑based university homepages were evaluated on a single date (February 2026).
    - Scores are the most recent available in the database.
    - Failed audits are stored individually and mapped to WCAG principles using a rule‑based system (keywords like “contrast” → Perceivable, “label” → Understandable, etc.).
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="margin-bottom: 20px;">
        <i class="bi bi-link-45deg" style="font-size: 1.2rem; margin-right: 10px;"></i>
        <strong>Resources</strong>
    </div>
    - [Google Lighthouse Documentation](https://developer.chrome.com/docs/lighthouse/)
    - [Web Content Accessibility Guidelines (WCAG) 2.1](https://www.w3.org/TR/WCAG21/)
    - [UK Equality Act 2010](https://www.legislation.gov.uk/ukpga/2010/15/contents)
    - [Public Sector Bodies Accessibility Regulations 2018](https://www.legislation.gov.uk/uksi/2018/952/contents/made)
    
    *For any questions or to report issues, please contact the developer.*
    """, unsafe_allow_html=True)