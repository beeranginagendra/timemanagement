import streamlit as st
from databricks import sql
from databricks.sdk.core import Config
from datetime import datetime, date
import pandas as pd
import calendar
import os

# Configure page
st.set_page_config(page_title="Timesheet Management", page_icon="📋", layout="wide")

# Initialize config
cfg = Config()

# Initialize session state
if 'employee_id' not in st.session_state:
    st.session_state.employee_id = None
if 'employee_name' not in st.session_state:
    st.session_state.employee_name = None
if 'doj' not in st.session_state:
    st.session_state.doj = None
if 'selected_year' not in st.session_state:
    st.session_state.selected_year = datetime.now().year
if 'selected_month' not in st.session_state:
    st.session_state.selected_month = datetime.now().month

# Get SQL Warehouse connection
@st.cache_resource
def get_sql_connection():
    """
    Connect to Databricks SQL Warehouse.
    For Databricks Apps, credentials are auto-injected.
    """
    try:
        # Get warehouse HTTP path from environment or use default
        http_path = os.environ.get('DATABRICKS_WAREHOUSE_HTTP_PATH', '/sql/1.0/warehouses/your-warehouse-id')
        
        server_hostname = cfg.host
        if server_hostname.startswith('https://'):
            server_hostname = server_hostname.replace('https://', '')
        elif server_hostname.startswith('http://'):
            server_hostname = server_hostname.replace('http://', '')
        
        return sql.connect(
            server_hostname=server_hostname,
            http_path=http_path,
            credentials_provider=lambda: cfg.authenticate,
        )
    except Exception as e:
        st.error(f"Failed to connect to SQL Warehouse: {str(e)}")
        return None

# Initialize database tables
def init_database():
    """Create Delta tables if they don't exist"""
    conn = get_sql_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cur:
            # Create employees table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS workspace.default.employees (
                    employee_id STRING NOT NULL,
                    employee_name STRING NOT NULL,
                    date_of_joining DATE NOT NULL,
                    department STRING,
                    email STRING,
                    manager_id STRING,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    CONSTRAINT employees_pk PRIMARY KEY (employee_id)
                )
            """)
            
            # Create timesheets table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS workspace.default.timesheets (
                    employee_id STRING NOT NULL,
                    date DATE NOT NULL,
                    hours_worked INT NOT NULL,
                    project_task STRING NOT NULL,
                    description STRING NOT NULL,
                    submission_timestamp TIMESTAMP,
                    updated_at TIMESTAMP,
                    CONSTRAINT timesheets_pk PRIMARY KEY (employee_id, date)
                )
            """)
            
            return True
    except Exception as e:
        st.error(f"Database initialization error: {str(e)}")
        return False

# Function to fetch employee details
def fetch_employee_details(emp_id):
    conn = get_sql_connection()
    if not conn:
        return None, None
    
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT employee_name, date_of_joining 
                FROM workspace.default.employees 
                WHERE employee_id = '{emp_id}'
            """)
            result = cur.fetchone()
            
            if result:
                return result[0], result[1]
            else:
                return None, None
    except Exception as e:
        st.error(f"Error fetching employee: {str(e)}")
        return None, None

# Function to fetch timesheet data for a specific month/year
def fetch_timesheets(emp_id, year, month):
    conn = get_sql_connection()
    if not conn:
        return pd.DataFrame()
    
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT 
                    date, 
                    hours_worked, 
                    project_task, 
                    description, 
                    submission_timestamp
                FROM workspace.default.timesheets
                WHERE employee_id = '{emp_id}'
                AND YEAR(date) = {year}
                AND MONTH(date) = {month}
                ORDER BY date DESC
            """)
            
            results = cur.fetchall()
            
            if results:
                return pd.DataFrame(results, columns=['Date', 'Hours', 'Project/Task', 'Description', 'Submitted'])
            else:
                return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching timesheets: {str(e)}")
        return pd.DataFrame()

# ============= MAIN APP UI =============

# Initialize database on first load
if init_database():
    st.title("📋 Timesheet Management System")
    st.caption("Powered by Databricks Delta Lake")
else:
    st.error("Failed to initialize database. Please check SQL Warehouse connection.")
    st.info("💡 Update the warehouse HTTP path in the app configuration or environment variables.")
    st.stop()

# ===== EMPLOYEE LOGIN SECTION =====
if st.session_state.employee_id is None:
    st.markdown("### 🔐 Employee Login")
    st.markdown("Enter your Employee ID to access your timesheet")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        emp_id_input = st.text_input("Employee ID", placeholder="Enter your employee ID")
    
    with col2:
        st.write("")
        st.write("")
        login_btn = st.button("Login", type="primary", use_container_width=True)
    
    if login_btn and emp_id_input:
        emp_name, emp_doj = fetch_employee_details(emp_id_input)
        
        if emp_name:
            st.session_state.employee_id = emp_id_input
            st.session_state.employee_name = emp_name
            st.session_state.doj = emp_doj
            st.success(f"Welcome, {emp_name}!")
            st.rerun()
        else:
            st.warning(f"⚠️ Employee ID '{emp_id_input}' not found.")
            st.info("Contact HR to register your employee ID in the system.")
    
    # Show instructions
    st.divider()
    st.markdown("""
    #### 📌 Instructions
    - Enter your Employee ID to view and submit timesheets
    - You'll see all your historical timesheets organized by year and month
    - Submit new timesheet entries for the current month
    - Contact HR if you don't have an Employee ID
    """)

# ===== LOGGED IN VIEW =====
else:
    # Header with employee info and logout
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.markdown(f"### 👤 {st.session_state.employee_name}")
        st.caption(f"Employee ID: {st.session_state.employee_id}")
    
    with col2:
        if st.session_state.doj:
            st.markdown(f"**Date of Joining:** {st.session_state.doj.strftime('%d %b %Y')}")
            tenure_days = (date.today() - st.session_state.doj).days
            tenure_years = tenure_days // 365
            st.caption(f"Tenure: {tenure_years} years, {tenure_days % 365} days")
    
    with col3:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.employee_id = None
            st.session_state.employee_name = None
            st.session_state.doj = None
            st.rerun()
    
    st.divider()
    
    # Get years from DOJ to current
    if st.session_state.doj:
        start_year = st.session_state.doj.year
    else:
        start_year = 2020
    
    current_year = datetime.now().year
    years = list(range(current_year, start_year - 1, -1))
    
    # ===== YEAR AND MONTH NAVIGATION =====
    st.markdown("### 📅 Timesheet History")
    
    # Year selector
    selected_year = st.selectbox(
        "Select Year",
        years,
        index=years.index(st.session_state.selected_year) if st.session_state.selected_year in years else 0
    )
    st.session_state.selected_year = selected_year
    
    # Month buttons
    st.markdown("**Select Month:**")
    month_names = list(calendar.month_name)[1:]
    
    cols_per_row = 4
    for i in range(0, 12, cols_per_row):
        cols = st.columns(cols_per_row)
        for j in range(cols_per_row):
            month_idx = i + j
            if month_idx < 12:
                month_num = month_idx + 1
                with cols[j]:
                    is_current = (month_num == datetime.now().month and selected_year == current_year)
                    button_type = "primary" if is_current else "secondary"
                    
                    if st.button(
                        month_names[month_idx],
                        key=f"month_{month_num}",
                        type=button_type,
                        use_container_width=True
                    ):
                        st.session_state.selected_month = month_num
    
    st.divider()
    
    # ===== DISPLAY SELECTED MONTH TIMESHEETS =====
    st.markdown(f"### 📊 {calendar.month_name[st.session_state.selected_month]} {st.session_state.selected_year} - Timesheet Details")
    
    timesheets_df = fetch_timesheets(
        st.session_state.employee_id,
        st.session_state.selected_year,
        st.session_state.selected_month
    )
    
    if not timesheets_df.empty:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Days Logged", len(timesheets_df))
        with col2:
            st.metric("Total Hours", f"{timesheets_df['Hours'].sum()}h")
        with col3:
            st.metric("Average Hours/Day", f"{timesheets_df['Hours'].mean():.1f}h")
        
        st.dataframe(timesheets_df, use_container_width=True, hide_index=True)
    else:
        st.info(f"No timesheet entries for {calendar.month_name[st.session_state.selected_month]} {st.session_state.selected_year}")
    
    st.divider()
    
    # ===== TIMESHEET ENTRY FORM (Only for current month) =====
    current_month = datetime.now().month
    current_year_check = datetime.now().year
    
    if st.session_state.selected_year == current_year_check and st.session_state.selected_month == current_month:
        st.markdown("### ✍️ Add New Timesheet Entry")
        
        with st.form("timesheet_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                entry_date = st.date_input(
                    "Date *",
                    value=date.today(),
                    max_value=date.today()
                )
            
            with col2:
                hours_worked = st.number_input(
                    "Hours Worked *",
                    min_value=0,
                    max_value=24,
                    value=8,
                    step=1
                )
            
            col1, col2 = st.columns(2)
            
            with col1:
                project_task = st.selectbox(
                    "Project/Task *",
                    options=["Development", "Testing", "Meetings", "Documentation", "Support", "Training", "Other"]
                )
            
            with col2:
                st.write("")
            
            description = st.text_area(
                "Work Description *",
                placeholder="Describe what you worked on today...",
                height=100
            )
            
            submitted = st.form_submit_button("📝 Submit Timesheet", type="primary", use_container_width=True)
            
            if submitted:
                if not description or len(description.strip()) < 10:
                    st.error("❌ Please provide a detailed description (at least 10 characters)")
                elif hours_worked < 0 or hours_worked > 24:
                    st.error("❌ Hours worked must be between 0 and 24")
                else:
                    conn = get_sql_connection()
                    if conn:
                        try:
                            with conn.cursor() as cur:
                                # Check if entry exists
                                cur.execute(f"""
                                    SELECT COUNT(*) FROM workspace.default.timesheets
                                    WHERE employee_id = '{st.session_state.employee_id}'
                                    AND date = DATE '{entry_date}'
                                """)
                                
                                exists = cur.fetchone()[0] > 0
                                
                                if exists:
                                    # Update existing entry
                                    cur.execute(f"""
                                        MERGE INTO workspace.default.timesheets AS target
                                        USING (
                                            SELECT 
                                                '{st.session_state.employee_id}' as employee_id,
                                                DATE '{entry_date}' as date,
                                                {int(hours_worked)} as hours_worked,
                                                '{project_task}' as project_task,
                                                '{description.replace("'", "''")}' as description,
                                                CURRENT_TIMESTAMP() as updated_at
                                        ) AS source
                                        ON target.employee_id = source.employee_id AND target.date = source.date
                                        WHEN MATCHED THEN UPDATE SET
                                            hours_worked = source.hours_worked,
                                            project_task = source.project_task,
                                            description = source.description,
                                            updated_at = source.updated_at
                                    """)
                                    st.success("✅ Timesheet updated successfully!")
                                else:
                                    # Insert new entry
                                    cur.execute(f"""
                                        INSERT INTO workspace.default.timesheets 
                                        (employee_id, date, hours_worked, project_task, description, submission_timestamp, updated_at)
                                        VALUES (
                                            '{st.session_state.employee_id}',
                                            DATE '{entry_date}',
                                            {int(hours_worked)},
                                            '{project_task}',
                                            '{description.replace("'", "''")}',
                                            CURRENT_TIMESTAMP(),
                                            CURRENT_TIMESTAMP()
                                        )
                                    """)
                                    st.success("✅ Timesheet submitted successfully!")
                                
                                st.balloons()
                                st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error submitting timesheet: {str(e)}")
    else:
        st.info(f"💡 Timesheet entry is only available for the current month. You are viewing {calendar.month_name[st.session_state.selected_month]} {st.session_state.selected_year}.")
        st.markdown("Navigate to the current month to add new entries.")
