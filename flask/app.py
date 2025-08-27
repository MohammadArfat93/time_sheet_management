from flask import Flask, render_template, request, redirect, jsonify,url_for, session
import pymysql
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Database Connection Function
def get_db_connection():
    return pymysql.connect(
        host="127.0.0.1",
        user="root",
        password="arfat@123",
        database="company_db",
        cursorclass=pymysql.cursors.DictCursor  # Ensure DictCursor is set here
    )




@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    print("Oyy 1")
    connection = get_db_connection()
    cursor = connection.cursor()
    
    if request.method == 'POST':
        print("Oyy 2")
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        query = "INSERT INTO employees (name, email, password, role) VALUES (%s, %s, %s, %s)"
        values = (name, email, password, role)
        print("Oyy 3")
        cursor.execute(query, values)
        connection.commit()
        print("Successfully")
        cursor.close()
        connection.close()

        return redirect(url_for('add_employee'))  # Redirect to home page after insertion

    return render_template('add_employee.html')


@app.route('/abouthtml', methods=['GET', 'POST'])
def abouthtml():
    return render_template('abouthtml.html')  # Correctly renders the template

@app.route('/contacthtml', methods=['GET', 'POST'])
def contacthtml():
    return render_template('contacthtml.html')  # Correctly renders the template

@app.route('/featureshtml', methods=['GET', 'POST'])
def featureshtml():
    return render_template('featureshtml.html')  # Correctly renders the template

@app.route('/project')
def project():
    return render_template('project.html')

@app.route('/report')
def timesheet_report():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Fetch total employees
    cursor.execute("SELECT COUNT(DISTINCT email) AS total_employees FROM employees")
    total_employees = cursor.fetchone()["total_employees"]
    
    # Fetch total projects
    cursor.execute("SELECT COUNT(DISTINCT project) AS total_projects FROM timesheets")
    total_projects = cursor.fetchone()["total_projects"]
    
    # Fetch ongoing projects
    # cursor.execute("SELECT COUNT(DISTINCT project_name) AS ongoing_projects FROM first WHERE status = 'Ongoing'")
    # ongoing_projects = cursor.fetchone()["ongoing_projects"]
    
    # Fetch completed projects
    cursor.execute("SELECT COUNT(DISTINCT project) AS completed_projects FROM timesheets")
    completed_projects = cursor.fetchone()["completed_projects"]
    
    # Fetch total hours worked
    cursor.execute("SELECT SUM(hours_worked) AS total_hours FROM timesheets")
    total_hours = cursor.fetchone()["total_hours"]
    
    # Fetch timesheet data
    cursor.execute("SELECT employee_name, project, start_date, hours_worked FROM timesheets ORDER BY start_date DESC")
    timesheet_data = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('report.html', 
                           total_employees=total_employees, 
                           total_projects=total_projects,
                        #    ongoing_projects=ongoing_projects,
                           completed_projects=completed_projects,
                           total_hours=total_hours, 
                           timesheet_data=timesheet_data, 
                           report_date=datetime.today().strftime('%Y-%m-%d'))

@app.route('/submited_timesheet', methods=['POST'])
def submited_timesheet():
    if request.method == 'POST':
        employee_name = "John Doe"  # Change this to fetch employee name dynamically
        project = request.form['project']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        hours_worked = request.form['hours_worked']

        connection = get_db_connection()
        cursor = connection.cursor()

        query = "INSERT INTO timesheets (employee_name, project, start_date, end_date, hours_worked) VALUES (%s, %s, %s, %s, %s)"
        values = (employee_name, project, start_date, end_date, hours_worked)

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for('employee_timesheet'))  # Redirect back to timesheet page

# Home/Login Page
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/loginpage', methods=['GET', 'POST'])
def loginpage():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        connection = get_db_connection()
        cursor = connection.cursor()

        query = "SELECT id, name, role FROM employees WHERE email=%s AND password=%s AND role=%s"
        cursor.execute(query, (email, password, role))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            session['user'] = user  # Store only id, name, and role in session
            if role == "manager":
                return redirect(url_for('manager_dashboard'))
            elif role == "employee":
                return redirect(url_for('employee_dashboard'))
        else:
            return "Invalid email or password", 401

    return render_template('loginpage.html')



# Employee Dashboard
@app.route('/dashboard1')
def employee_dashboard():
    if 'user' not in session or not session['user'] or session['user'].get('role') != 'employee':

        return redirect(url_for('home'))
    
    connection = get_db_connection()
    cursor = connection.cursor()

    # Fetch timesheet data for the logged-in employee
    query = """SELECT t.employee_name, t.project, t.start_date, t.end_date, t.hours_worked 
               FROM timesheets t 
               WHERE t.employee_id = %s"""
    cursor.execute(query, (session['user']['id'],))
    timesheet_entries = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('employee.html', user=session['user'], timesheet_entries=timesheet_entries)

# Submit Timesheet
@app.route('/submit_timesheet', methods=['POST'])
def submit_timesheet():
    if 'user' not in session or session['user']['role'] != 'employee':
        return redirect(url_for('home'))

    employee_id = session['user']['id']
    employee_name = session['user']['name']
    project = request.form.get('project')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    hours_worked = request.form.get('hours_worked')

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """INSERT INTO timesheets (employee_id, employee_name, project, start_date, end_date, hours_worked) 
               VALUES (%s, %s, %s, %s, %s, %s)"""
    cursor.execute(query, (employee_id, employee_name, project, start_date, end_date, hours_worked))
    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for('employee_dashboard'))

@app.route('/delete_timesheet/<int:id>')
def delete_timesheet(id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM timesheets WHERE id = %s", (id,))
    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for('employee_timesheet'))  # Fixed redirect

@app.route('/employee_timesheet')
def employee_timesheet():
    if 'user' not in session:
        return redirect(url_for('home'))
    
    employee_id = session['user'].get('id')  # Fetch user ID safely

    print("Employee ID:", employee_id)  # Debugging: Check if ID exists

    if not employee_id:
        return "Error: No employee ID found in session", 400

    try:
        employee_id = int(employee_id)
    except ValueError:
        return "Error: Invalid Employee ID", 400

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM timesheets"  # No WHERE clause since we need all employees
    cursor.execute(query)  # Remove parameters

    timesheet_entries = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('employee_timesheet.html', timesheet_entries=timesheet_entries)

@app.route('/edit_timesheet/<int:id>', methods=['GET', 'POST'])
def edit_timesheet(id):
    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        project = request.form['project']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        hours_worked = request.form['hours_worked']

        query = "UPDATE timesheets SET project = %s, start_date = %s, end_date = %s, hours_worked = %s WHERE id = %s"
        values = (project, start_date, end_date, hours_worked, id)

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for('employee_timesheet'))  # Redirect to the timesheet page

    # Fetch existing timesheet entry
    cursor.execute("SELECT * FROM timesheets WHERE id = %s", (id,))
    entry = cursor.fetchone()

    cursor.close()
    connection.close()

    if entry:
        return render_template('edit_timesheet.html', entry=entry)  # Render edit form
    else:
        return "Error: Timesheet entry not found", 404

@app.route('/report')
def reports():
    connection = get_db_connection()
    cursor = connection.cursor()

    # Get completed projects per month
    cursor.execute("""
        SELECT MONTH(end_date) AS month, COUNT(*) AS project_count 
        FROM timesheets 
        WHERE end_date IS NOT NULL 
        GROUP BY MONTH(end_date)
    """)
    projects_per_month = cursor.fetchall()

    # Get completion status
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN end_date IS NOT NULL THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN end_date IS NULL THEN 1 ELSE 0 END) AS ongoing
        FROM timesheets
    """)
    completion_status = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        'report.html',
        projects_per_month=projects_per_month,
        completion_status=completion_status
    )
# Manager Dashboard (Placeholder)
# Manager Dashboard Route
@app.route('/dashboard')
def manager_dashboard():
    if 'user' not in session or session['user']['role'] != 'manager':
        return redirect(url_for('home'))
    
    return render_template('manager.html', name=session['user']['name'])



# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
