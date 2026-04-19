# Quick Start Guide - Timesheet App Deployment

Since Lakebase is not available in your workspace, this app uses **Delta tables with SQL Warehouses** - available in all Databricks workspaces!

## ⚡ 3-Step Deployment (15 minutes)

### Step 1: Find Your SQL Warehouse (3 minutes)

1. **Navigate to SQL Warehouses:**
   - In Databricks, click **SQL Warehouses** in the left sidebar
   - Or: Click app switcher (⊞) → **SQL**

2. **Select or create a warehouse:**
   - If you have existing warehouses, select any **running** warehouse
   - If none exist, click **Create SQL Warehouse**:
     - Name: `Timesheet Warehouse`
     - Cluster size: `2X-Small` (sufficient for 100-120 users)
     - Type: **Serverless** (recommended) or **Pro**
     - Click **Create**

3. **Get the HTTP Path:**
   - Click on your warehouse name
   - Go to **Connection Details** tab
   - Copy the **HTTP Path** (looks like: `/sql/1.0/warehouses/abc123xyz`)
   - **Save this** - you'll need it in Step 3

###Step 2: Create Tables & Sample Data (5 minutes)

1. **Open SQL Editor:**
   - Click **SQL Editor** in the left sidebar
   - Or: App switcher (⊞) → **SQL** → **SQL Editor**

2. **Select your warehouse:**
   - In the top dropdown, select the warehouse you just created/found

3. **Run setup script:**
   - Open the file `setup_tables.sql` in your repo
   - Copy the entire content
   - Paste into SQL Editor
   - Click **Run** or press `Ctrl+Enter`

4. **Verify success:**
   - You should see output showing:
     - `employees: 10` rows
     - `timesheets: 6` rows
   - Tables created in: `workspace.default.employees` and `workspace.default.timesheets`

### Step 3: Deploy Databricks App (7 minutes)

#### Option A: Deploy from Workspace (Easiest)

1. **Navigate to Apps:**
   ```
   App switcher (⊞) → Databricks Apps → Create App
   ```

2. **Configure app:**
   - Click **Create App**
   - Choose **Streamlit** template or **Custom App**
   - **Source code:**
     - Select **Workspace folder**
     - Browse to: `/Repos/beeranginagendra@gmail.com/timemanagement_repo/timesheet-streamlit-app`
   - **App name:** `timesheet-management`
   - **Description:** Employee timesheet tracking system

3. **Add SQL Warehouse (IMPORTANT):**
   - In app configuration, find **"Environment Variables"** or **"Configuration"**
   - Add this variable:
     - Name: `DATABRICKS_WAREHOUSE_HTTP_PATH`
     - Value: *Paste the HTTP path you copied in Step 1*
     - Example: `/sql/1.0/warehouses/abc123xyz`

4. **Deploy:**
   - Click **Deploy** button
   - Wait 2-3 minutes for deployment
   - Status will show: Building → Running

#### Option B: Deploy from Git

1. **Push to Git first:**
   ```bash
   cd /Workspace/Repos/beeranginagendra@gmail.com/timemanagement_repo/timesheet-streamlit-app
   git add .
   git commit -m "Milestone 1: Delta tables version"
   git push origin main
   ```

2. **Create app from Git:**
   - App switcher (⊞) → Databricks Apps → Create App
   - Source: **Git repository**
   - Repository URL: Your Git repo URL
   - Branch: `main`
   - Path: `/timesheet-streamlit-app` (if nested)
   
3. **Add environment variable:**
   - Name: `DATABRICKS_WAREHOUSE_HTTP_PATH`
   - Value: Your warehouse HTTP path from Step 1

4. **Deploy and wait**

### Step 4: Test the App (2 minutes)

1. **Access app URL:**
   - In Databricks Apps list, click on your app
   - Copy the app URL
   - Open in new browser tab

2. **Test login:**
   - Enter employee ID: `EMP001`
   - Should see: "Welcome, John Doe!"
   - DOJ: 15 Jan 2020

3. **Test features:**
   - ✅ View current month timesheets (sample data visible)
   - ✅ Check metrics display
   - ✅ Try submitting a new entry
   - ✅ Navigate to different months/years

## 🎉 You're Done!

Your timesheet app is now live and ready for your team!

## 📤 Next Steps

### Share with Your Team

1. **Get the app URL** from Databricks Apps dashboard
2. **Set permissions:**
   - In app details, click **Share**
   - Add users/groups
   - Permission: **CAN USE** (not CAN MANAGE)
   - Click **Save**
3. **Send URL to employees** with their employee IDs

### Add Your Employees

Run this SQL to add employees in bulk:

```sql
INSERT INTO workspace.default.employees 
(employee_id, employee_name, date_of_joining, department, email, created_at, updated_at)
VALUES
    ('EMP011', 'Alice Johnson', '2022-01-10', 'HR', 'alice@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP012', 'Bob Martinez', '2021-05-15', 'Finance', 'bob@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    -- Add all your employees here...
    ('EMP120', 'Zara Williams', '2023-03-20', 'Sales', 'zara@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP());
```

Or import from CSV:
1. SQL Editor → Click **+** → **Upload File**
2. Select your employee CSV file
3. Map columns to table schema
4. Import

## ❓ Troubleshooting

### "Failed to connect to SQL Warehouse"
- **Check:** Warehouse is **running** (not stopped)
- **Fix:** Start the warehouse from SQL Warehouses page
- **Verify:** HTTP path is correct in environment variable

### "Table employees does not exist"
- **Fix:** Run `setup_tables.sql` in SQL Editor
- **Verify:** Query `SELECT * FROM workspace.default.employees LIMIT 10;`

### "Employee not found"
- **Check:** Employee exists in database
- **Fix:** Insert employee via SQL or import CSV

### App is slow
- **Check:** SQL Warehouse size (2X-Small may be too small for 100+ concurrent users)
- **Fix:** Scale up warehouse to Small or Medium
- **Settings:** SQL Warehouses → Your warehouse → Edit → Change size

## 🔄 Switching to Lakebase Later

If Lakebase becomes available in your workspace:
1. Contact your Databricks admin to enable it
2. I can help you migrate from Delta tables → Lakebase
3. Migration is simple - just change the connection logic
4. No data loss - we'll sync data from Delta to Lakebase

## 📞 Need Help?

Refer to:
- **README.md** - Full documentation
- **DEPLOYMENT.md** - Detailed deployment guide
- **setup_tables.sql** - Database schema reference

Questions? Let me know and I'll help you troubleshoot!
