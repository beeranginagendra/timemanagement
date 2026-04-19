# Deployment Checklist - Lakebase Timesheet App

Follow these steps to deploy your timesheet management system.

## ☑️ Pre-Deployment Checklist

- [ ] Databricks workspace with serverless compute enabled
- [ ] Git repository set up and accessible
- [ ] Access to create Databricks Apps
- [ ] Permissions to create Lakebase projects

## 📋 Step-by-Step Deployment

### 1. Create Lakebase Project (5 minutes)

1. **Navigate to Lakebase:**
   ```
   Click app switcher (⊞) → Lakebase → Autoscaling
   ```

2. **Create new project:**
   - Click **"New project"**
   - Project name: `timesheet-db`
   - Postgres version: `17` (latest)
   - Click **"Create"**
   
3. **Wait for activation:**
   - Status should change from "Provisioning" → "Active" (~1 minute)
   - Production branch is created automatically

4. **Setup database schema:**
   - Click on your project
   - Select **"production"** branch
   - Open **SQL Editor**
   - Copy entire contents of `setup_lakebase.sql`
   - Click **"Run"** or press `Ctrl+Enter`
   
5. **Verify tables created:**
   ```sql
   -- Should show 2 tables
   SELECT table_name FROM information_schema.tables 
   WHERE table_schema = 'public';
   
   -- Should return 10 employees
   SELECT COUNT(*) FROM employees;
   
   -- Should return 6 sample timesheets
   SELECT COUNT(*) FROM timesheets;
   ```

### 2. Prepare Code (2 minutes)

1. **Review files in repository:**
   ```bash
   cd /Workspace/Repos/beeranginagendra@gmail.com/timemanagement_repo/timesheet-streamlit-app
   ls -la
   ```
   
   Verify you have:
   - `app.py` (14KB)
   - `requirements.txt` (33 bytes)
   - `app.yaml` (62 bytes)
   - `setup_lakebase.sql` (4.2KB)
   - `README.md` (9KB)
   - `.gitignore`

2. **Commit and push to Git:**
   ```bash
   git add .
   git commit -m "Milestone 1: Lakebase integration complete"
   git push origin main
   ```

### 3. Create Databricks App (5 minutes)

1. **Navigate to Apps:**
   ```
   Click app switcher (⊞) → Databricks Apps
   ```

2. **Create new app:**
   - Click **"Create App"**
   - Choose **"Custom App"** (or use Streamlit template)

3. **Configure app source:**
   - **Option A - From Git (Recommended):**
     - Source type: **Git repository**
     - Repository URL: Your Git repo URL
     - Branch: `main`
     - Path: `/timesheet-streamlit-app` (if nested)
   
   - **Option B - From Workspace:**
     - Source type: **Workspace folder**
     - Path: `/Workspace/Repos/.../timesheet-streamlit-app`

4. **Add Lakebase resource (CRITICAL):**
   - In app configuration, find **"Resources"** section
   - Click **"Add resource"** → **"Lakebase"**
   - Project: Select `timesheet-db`
   - Branch: `production`
   - **This step auto-configures all connection credentials!**

5. **Name your app:**
   - App name: `timesheet-management` (or your choice)
   - Description: "Employee timesheet tracking system"

6. **Deploy:**
   - Click **"Deploy"** button
   - Wait ~2-3 minutes for deployment
   - Status will show: Building → Running

### 4. Verify Deployment (2 minutes)

1. **Check app status:**
   - In Databricks Apps list, find your app
   - Status should be **"Running"** (green)
   - If "Failed", check deployment logs

2. **Access app URL:**
   - Click on your app name
   - Copy the app URL (looks like: `https://....databricks.com/serving/apps/...`)
   - Open in new browser tab

3. **Test login:**
   - Try logging in with: `EMP001`
   - Should see: "Welcome, John Doe!"
   - DOJ should show: "15 Jan 2020"

4. **Test features:**
   - [ ] Navigate to April 2026 (sample data exists)
   - [ ] View historical timesheets (should see 3 entries for EMP001)
   - [ ] Check metrics display correctly
   - [ ] Navigate to current month
   - [ ] Try submitting a new timesheet entry
   - [ ] Verify entry appears in table after submission

### 5. Configure Access (5 minutes)

1. **Share app with team:**
   - In app details, click **"Share"** button
   - Add users or groups
   - Permission level: **"CAN USE"** (not CAN MANAGE)
   - Click **"Save"**

2. **Communicate to employees:**
   - Send app URL to all 100-120 employees
   - Provide employee IDs if not already known
   - Share login instructions
   - Set expectations for daily submissions

3. **Monitor initial usage:**
   - Check Lakebase query history
   - Review app logs for errors
   - Collect feedback from early users

## 🐛 Troubleshooting

### App won't start

**Symptom:** App status shows "Failed" or "Error"

**Check:**
1. View deployment logs (click on failed deployment)
2. Common issues:
   - Missing `requirements.txt`
   - Syntax errors in `app.py`
   - Missing `app.yaml`

**Fix:**
- Review logs for specific error
- Fix code issue
- Redeploy via **"Deploy"** button

### Can't connect to Lakebase

**Symptom:** App shows "Failed to connect to Lakebase"

**Check:**
1. Lakebase resource is added to app
2. Lakebase compute is "Active" (not stopped)
3. Branch is "production"

**Fix:**
- App settings → Resources → Add Lakebase
- Select correct project and branch
- Redeploy app

### Employee not found

**Symptom:** Login shows "Employee ID not found"

**Check:**
1. Employee exists in database:
   ```sql
   SELECT * FROM employees WHERE employee_id = 'EMP001';
   ```

**Fix:**
- Run `setup_lakebase.sql` if tables are empty
- Add employee via SQL:
  ```sql
  INSERT INTO employees (employee_id, employee_name, date_of_joining, department)
  VALUES ('EMP011', 'New Employee', '2024-01-01', 'Engineering');
  ```

### No timesheets showing

**Symptom:** Month view is empty despite data existing

**Check:**
1. Data exists in database:
   ```sql
   SELECT * FROM timesheets WHERE employee_id = 'EMP001';
   ```
2. Date filters are correct (year/month)

**Fix:**
- Verify sample data with current dates
- Add test timesheet for current month
- Check browser console for JavaScript errors

### Performance issues

**Symptom:** App is slow or unresponsive

**Check:**
1. Lakebase compute status (should be "Active")
2. Number of concurrent users
3. Query performance in Lakebase logs

**Fix:**
- Scale up Lakebase compute (Settings → Compute)
- Add additional indexes if needed
- Enable query caching in app

## 📊 Post-Deployment Tasks

### Week 1: Monitor & Support

- [ ] Monitor app usage daily
- [ ] Track error logs in both app and Lakebase
- [ ] Respond to user questions/issues quickly
- [ ] Collect feature requests

### Week 2: Bulk Data Load

- [ ] Export employee list from HR system
- [ ] Format as CSV matching schema
- [ ] Import via Lakebase SQL Editor
- [ ] Verify all employees can log in
- [ ] Send credentials to new employees

### Month 1: Optimize & Scale

- [ ] Review query performance
- [ ] Add indexes if needed
- [ ] Adjust Lakebase compute sizing
- [ ] Plan Milestone 2 features (admin dashboard)

## 🎯 Success Criteria

Your deployment is successful when:

- ✅ All 100-120 employees can log in
- ✅ Employees can view their historical timesheets
- ✅ Employees can submit daily timesheets
- ✅ No data loss or corruption
- ✅ Response time < 2 seconds for all operations
- ✅ Zero downtime during business hours
- ✅ 95%+ daily submission rate

## 📞 Support Contacts

- **Technical issues:** Your Databricks admin
- **Employee data issues:** HR department
- **Feature requests:** Product team
- **Urgent issues:** Emergency support channel

## 📚 Next Steps

After successful deployment:
1. Review [README.md](README.md) for detailed documentation
2. Plan Milestone 2: Admin dashboard
3. Setup automated reminders (Milestone 3)
4. Integrate with payroll system (future)

---

**Deployment Date:** _____________

**Deployed By:** _____________

**App URL:** _____________

**Lakebase Project:** _____________
