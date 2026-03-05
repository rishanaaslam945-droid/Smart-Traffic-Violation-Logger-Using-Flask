from flask import Flask, render_template, request, redirect
from models import db, Violation
import qrcode
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///violations.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create Database
with app.app_context():
    db.create_all()


# Home Page
@app.route('/')
def home():
    return render_template("search.html")


# Add Violation
@app.route('/add', methods=['GET', 'POST'])
def add_violation():

    if request.method == 'POST':

        vehicle = request.form['vehicle']
        violation = request.form['violation']
        location = request.form['location']
        date = request.form['date']
        fine = request.form['fine']

        new_violation = Violation(
            vehicle_number=vehicle,
            violation_type=violation,
            location=location,
            date=date,
            fine_amount=fine
        )

        db.session.add(new_violation)
        db.session.commit()

        # Generate QR Code
        url = f"http://127.0.0.1:5000/status/{new_violation.id}"

        qr = qrcode.make(url)

        if not os.path.exists("static"):
            os.makedirs("static")

        qr_path = f"static/qr_{new_violation.id}.png"
        qr.save(qr_path)

        return redirect('/')

    return render_template("add_violation.html")


# Search Violation
@app.route('/search', methods=['POST'])
def search():

    vehicle = request.form['vehicle']
    vtype = request.form.get('type')

    query = Violation.query.filter_by(vehicle_number=vehicle)

    if vtype:
        query = query.filter_by(violation_type=vtype)

    records = query.all()

    return render_template("results.html", records=records)


# Status Page (QR Redirect)
@app.route('/status/<int:id>')
def status(id):

    record = Violation.query.get(id)

    return render_template("status.html", record=record)


# Mark Fine as Paid
@app.route('/pay/<int:id>')
def pay(id):

    record = Violation.query.get(id)

    if record:
        record.status = "Paid"
        db.session.commit()

    return redirect('/')


# Run App
if __name__ == "__main__":
    app.run(debug=True)