-- Setup script for Timesheet Management System (Delta Tables)
-- Run this in Databricks SQL Editor to create tables and sample data

-- Create employees table with primary key constraint (informational)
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
);

-- Create timesheets table with composite primary key (informational)
CREATE TABLE IF NOT EXISTS workspace.default.timesheets (
    employee_id STRING NOT NULL,
    date DATE NOT NULL,
    hours_worked INT NOT NULL,
    project_task STRING NOT NULL,
    description STRING NOT NULL,
    submission_timestamp TIMESTAMP,
    updated_at TIMESTAMP,
    CONSTRAINT timesheets_pk PRIMARY KEY (employee_id, date)
);

-- Insert sample employees for testing
INSERT INTO workspace.default.employees 
(employee_id, employee_name, date_of_joining, department, email, created_at, updated_at)
VALUES
    ('EMP001', 'John Doe', '2020-01-15', 'Engineering', 'john.doe@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP002', 'Jane Smith', '2019-06-01', 'Product Management', 'jane.smith@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP003', 'Mike Johnson', '2021-03-10', 'Engineering', 'mike.johnson@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP004', 'Sarah Williams', '2020-08-20', 'Data Science', 'sarah.williams@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP005', 'David Brown', '2018-11-05', 'Engineering', 'david.brown@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP006', 'Emily Davis', '2021-01-12', 'Design', 'emily.davis@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP007', 'Robert Miller', '2019-04-18', 'DevOps', 'robert.miller@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP008', 'Lisa Anderson', '2020-09-22', 'QA', 'lisa.anderson@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP009', 'James Wilson', '2021-07-30', 'Support', 'james.wilson@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP010', 'Maria Garcia', '2019-12-01', 'Product Management', 'maria.garcia@company.com', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP());

-- Insert sample timesheet data for testing (using current month for visibility)
INSERT INTO workspace.default.timesheets 
(employee_id, date, hours_worked, project_task, description, submission_timestamp, updated_at)
VALUES
    ('EMP001', CURRENT_DATE() - INTERVAL 2 DAYS, 8, 'Development', 'Worked on user authentication module and implemented JWT tokens for secure login', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP001', CURRENT_DATE() - INTERVAL 1 DAY, 9, 'Development', 'Fixed bugs in payment processing system and added comprehensive unit tests', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP001', CURRENT_DATE(), 7, 'Meetings', 'Sprint planning session, daily standup, and architecture review meeting with team', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP002', CURRENT_DATE() - INTERVAL 2 DAYS, 8, 'Documentation', 'Updated product requirements document and created detailed user stories for next sprint', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP002', CURRENT_DATE() - INTERVAL 1 DAY, 8, 'Meetings', 'Conducted customer interviews and delivered stakeholder presentations', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()),
    ('EMP003', CURRENT_DATE() - INTERVAL 2 DAYS, 8, 'Testing', 'Performed integration testing and wrote automated test cases for API endpoints', CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP());

-- Verify table creation and data
SELECT 'employees' AS table_name, COUNT(*) AS row_count FROM workspace.default.employees
UNION ALL
SELECT 'timesheets' AS table_name, COUNT(*) AS row_count FROM workspace.default.timesheets;

-- Show employee summary
SELECT 
    e.employee_id,
    e.employee_name,
    e.department,
    e.date_of_joining,
    COUNT(t.date) AS timesheet_entries,
    COALESCE(SUM(t.hours_worked), 0) AS total_hours
FROM workspace.default.employees e
LEFT JOIN workspace.default.timesheets t ON e.employee_id = t.employee_id
GROUP BY e.employee_id, e.employee_name, e.department, e.date_of_joining
ORDER BY e.employee_name;

-- Show monthly timesheet summary
SELECT 
    YEAR(date) AS year,
    MONTH(date) AS month,
    COUNT(*) AS total_entries,
    SUM(hours_worked) AS total_hours,
    AVG(hours_worked) AS avg_hours_per_day
FROM workspace.default.timesheets
GROUP BY YEAR(date), MONTH(date)
ORDER BY year DESC, month DESC;
