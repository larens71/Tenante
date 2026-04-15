from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Home
@app.route('/')
def home():
    return render_template('index.html')


# View Tenants
@app.route('/tenants')
def tenants():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tenants")
    data = cursor.fetchall()
    conn.close()
    return render_template('tenants.html', tenants=data)


# Add Tenant
@app.route('/add_tenant', methods=['GET', 'POST'])
def add_tenant():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tenants (name, phone) VALUES (?, ?)", (name, phone))
        conn.commit()
        conn.close()

        return "Tenant saved successfully!"

    return render_template('add_tenant.html')


# Add Property
@app.route('/add_property', methods=['GET', 'POST'])
def add_property():
    if request.method == 'POST':
        address = request.form['address']
        rent = request.form['rent']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO properties (address, rent) VALUES (?, ?)", (address, rent))
        conn.commit()
        conn.close()

        return "Property added successfully!"

    return render_template('add_property.html')


# View Properties
@app.route('/properties')
def properties():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM properties")
    data = cursor.fetchall()
    conn.close()
    return render_template('properties.html', properties=data)


# 🔗 Assign Tenant
@app.route('/assign', methods=['GET', 'POST'])
def assign():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        tenant_id = request.form['tenant_id']
        property_id = request.form['property_id']

        cursor.execute(
            "INSERT INTO tenant_property (tenant_id, property_id) VALUES (?, ?)",
            (tenant_id, property_id)
        )

        conn.commit()
        conn.close()

        return "Assigned successfully!"

    cursor.execute("SELECT * FROM tenants")
    tenants = cursor.fetchall()

    cursor.execute("SELECT * FROM properties")
    properties = cursor.fetchall()

    conn.close()

    return render_template('assign.html', tenants=tenants, properties=properties)

# Record Payment
@app.route('/payment', methods=['GET', 'POST'])
def payment():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        tenant_id = request.form['tenant_id']
        amount = request.form['amount']
        date = request.form['date']
        status = request.form['status']

        cursor.execute(
            "INSERT INTO payments (tenant_id, amount, date, status) VALUES (?, ?, ?, ?)",
            (tenant_id, amount, date, status)
        )

        conn.commit()
        conn.close()

        return "Payment recorded!"

    cursor.execute("SELECT * FROM tenants")
    tenants = cursor.fetchall()

    conn.close()

    return render_template('payment.html', tenants=tenants)


# View Payments
@app.route('/payments')
def payments():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    SELECT payments.id, tenants.name, payments.amount, payments.date, payments.status
    FROM payments
    JOIN tenants ON payments.tenant_id = tenants.id
    ''')

    data = cursor.fetchall()
    conn.close()

    return render_template('payments.html', payments=data)

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Total tenants
    cursor.execute("SELECT COUNT(*) FROM tenants")
    total_tenants = cursor.fetchone()[0]

    # Total properties
    cursor.execute("SELECT COUNT(*) FROM properties")
    total_properties = cursor.fetchone()[0]

    # Total income
    cursor.execute("SELECT SUM(amount) FROM payments WHERE status='Paid'")
    total_income = cursor.fetchone()[0] or 0

    # Pending payments
    cursor.execute("SELECT COUNT(*) FROM payments WHERE status='Pending'")
    pending = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        tenants=total_tenants,
        properties=total_properties,
        income=total_income,
        pending=pending
    )


# 🚨 ALWAYS LAST
if __name__ == '__main__':
    app.run(debug=True)