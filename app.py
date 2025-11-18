import os
import csv
import io
import logging
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
from flask_sqlalchemy import SQLAlchemy
import dateutil.parser

# Configure logging
logging.basicConfig(
    filename='error.log',
    level=logging.ERROR,
    format='%(asctime)s %(levelname)s %(name)s %(message)s'
)

# ---------- App & Config ----------
app = Flask(__name__)

# SECRET_KEY from environment (Render) or fallback for local dev
app.secret_key = os.environ.get("SECRET_KEY", "ctdi-repair-secret-key-change-in-production")

# DATABASE: prefer DATABASE_URL from env (Render). Fallback to local sqlite file repairs.db
basedir = os.path.abspath(os.path.dirname(__file__))
local_sqlite = f"sqlite:///{os.path.join(basedir, 'repairs.db')}"
database_url = os.environ.get("DATABASE_URL", local_sqlite)

# Render (and some providers) sometimes give 'postgres://'
# SQLAlchemy expects 'postgresql://'
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Allowed status values
ALLOWED_STATUSES = ['Received', 'Diagnosing', 'Repairing', 'Completed', 'Delivered']

# Repair Model
class Repair(db.Model):
    __tablename__ = 'repairs'
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(100))
    device = db.Column(db.String(100))
    issue = db.Column(db.String(200))
    status = db.Column(db.String(50))
    date_received = db.Column(db.String(50))


# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Date parsing utility
def parse_date(date_string):
    """Parse various date formats and return ISO format (YYYY-MM-DD) or None"""
    if not date_string or not date_string.strip():
        return None

    date_string = date_string.strip()

    try:
        # Try dateutil parser first
        parsed_date = dateutil.parser.parse(date_string)
        return parsed_date.strftime('%Y-%m-%d')
    except Exception:
        # Fallback to manual parsing
        formats = [
            '%Y-%m-%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%Y/%m/%d',
            '%d %b %Y',
            '%d %B %Y',
            '%b %d, %Y',
            '%B %d, %Y'
        ]

        for fmt in formats:
            try:
                parsed_date = datetime.strptime(date_string, fmt)
                return parsed_date.strftime('%Y-%m-%d')
            except Exception:
                continue

        # If all parsing fails, return None and log
        logging.warning(f"Could not parse date: {date_string}")
        return None


# ---------- Routes ----------
@app.route('/login', methods=['GET'])
def login():
    if 'logged_in' in session:
        return redirect(url_for('index'))
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login_post():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    if username == 'admin' and password == 'ctdi123':
        session['logged_in'] = True
        return redirect(url_for('index'))
    else:
        flash('Invalid username or password', 'error')
        return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


@app.route('/')
@login_required
def index():
    # Get filter parameters
    q = request.args.get('q', '').strip()
    status_filter = request.args.get('status', '').strip()
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()

    # Build query
    query = Repair.query

    if q:
        search_term = f'%{q}%'
        query = query.filter(
            db.or_(
                Repair.customer.ilike(search_term),
                Repair.device.ilike(search_term),
                Repair.issue.ilike(search_term)
            )
        )

    if status_filter and status_filter in ALLOWED_STATUSES:
        query = query.filter(Repair.status == status_filter)

    if start_date:
        query = query.filter(Repair.date_received >= start_date)

    if end_date:
        query = query.filter(Repair.date_received <= end_date)

    # Get repairs ordered by ID (newest first)
    repairs = query.order_by(Repair.id.desc()).all()

    # Calculate stats
    total = len(repairs)
    completed = len([r for r in repairs if r.status == 'Completed'])
    delivered = len([r for r in repairs if r.status == 'Delivered'])
    pending = len([r for r in repairs if r.status in ['Received', 'Diagnosing', 'Repairing']])

    return render_template('index.html',
                           repairs=repairs,
                           stats={'total': total, 'completed': completed,
                                  'delivered': delivered, 'pending': pending},
                           filters={'q': q, 'status': status_filter,
                                    'start_date': start_date, 'end_date': end_date})


@app.route('/add')
@login_required
def add():
    return render_template('add.html', statuses=ALLOWED_STATUSES)


@app.route('/add', methods=['POST'])
@login_required
def add_post():
    try:
        customer = request.form.get('customer', '').strip()
        device = request.form.get('device', '').strip()
        issue = request.form.get('issue', '').strip()
        status = request.form.get('status', '').strip()
        date_received = request.form.get('date_received', '').strip()

        # Validation
        if not customer or not device:
            flash('Customer and Device are required fields', 'error')
            return redirect(url_for('add'))

        if status not in ALLOWED_STATUSES:
            flash('Invalid status selected', 'error')
            return redirect(url_for('add'))

        # Parse and normalize date
        normalized_date = parse_date(date_received)

        # Create new repair
        repair = Repair(
            customer=customer,
            device=device,
            issue=issue[:200] if issue else '',  # Limit to 200 chars
            status=status,
            date_received=normalized_date
        )

        db.session.add(repair)
        db.session.commit()

        flash('Repair job created successfully', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        logging.error(f"Error creating repair: {str(e)}", exc_info=True)
        flash('An error occurred while creating the repair job', 'error')
        return redirect(url_for('add'))


@app.route('/edit/<int:id>')
@login_required
def edit(id):
    repair = Repair.query.get_or_404(id)
    return render_template('edit.html', repair=repair, statuses=ALLOWED_STATUSES)


@app.route('/edit/<int:id>', methods=['POST'])
@login_required
def edit_post(id):
    repair = Repair.query.get_or_404(id)

    try:
        customer = request.form.get('customer', '').strip()
        device = request.form.get('device', '').strip()
        issue = request.form.get('issue', '').strip()
        status = request.form.get('status', '').strip()
        date_received = request.form.get('date_received', '').strip()

        # Validation
        if not customer or not device:
            flash('Customer and Device are required fields', 'error')
            return redirect(url_for('edit', id=id))

        if status not in ALLOWED_STATUSES:
            flash('Invalid status selected', 'error')
            return redirect(url_for('edit', id=id))

        # Update repair
        repair.customer = customer
        repair.device = device
        repair.issue = issue[:200] if issue else ''
        repair.status = status
        repair.date_received = parse_date(date_received)

        db.session.commit()

        flash('Repair job updated successfully', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        logging.error(f"Error updating repair {id}: {str(e)}", exc_info=True)
        flash('An error occurred while updating the repair job', 'error')
        return redirect(url_for('edit', id=id))


@app.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    repair = Repair.query.get_or_404(id)

    try:
        db.session.delete(repair)
        db.session.commit()
        flash('Repair job deleted successfully', 'success')
    except Exception as e:
        logging.error(f"Error deleting repair {id}: {str(e)}", exc_info=True)
        flash('An error occurred while deleting the repair job', 'error')

    return redirect(url_for('index'))


@app.route('/export')
@login_required
def export():
    try:
        # Get filter parameters
        q = request.args.get('q', '').strip()
        status_filter = request.args.get('status', '').strip()
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        # Build query
        query = Repair.query

        if q:
            search_term = f'%{q}%'
            query = query.filter(
                db.or_(
                    Repair.customer.ilike(search_term),
                    Repair.device.ilike(search_term),
                    Repair.issue.ilike(search_term)
                )
            )

        if status_filter and status_filter in ALLOWED_STATUSES:
            query = query.filter(Repair.status == status_filter)

        if start_date:
            query = query.filter(Repair.date_received >= start_date)

        if end_date:
            query = query.filter(Repair.date_received <= end_date)

        repairs = query.order_by(Repair.id.desc()).all()

        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)

        # Write header
        writer.writerow(['ID', 'Customer', 'Device', 'Issue', 'Status', 'Date Received'])

        # Write data
        for repair in repairs:
            writer.writerow([
                repair.id,
                repair.customer or '',
                repair.device or '',
                repair.issue or '',
                repair.status or '',
                repair.date_received or ''
            ])

        # Create response
        output.seek(0)
        response = Response(output.getvalue(), mimetype='text/csv')
        response.headers['Content-Disposition'] = 'attachment; filename=repair_jobs.csv'
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'

        return response

    except Exception as e:
        logging.error(f"Error exporting CSV: {str(e)}", exc_info=True)
        flash('An error occurred while exporting the data', 'error')
        return redirect(url_for('index'))


# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html', error_code=404, error_message='Page not found'), 404


@app.errorhandler(500)
def internal_error(error):
    logging.error(f"500 error: {str(error)}", exc_info=True)
    return render_template('error.html', error_code=500, error_message='Internal server error'), 500


# Ensure database tables exist (runs at startup)
with app.app_context():
    try:
        db.create_all()
        print("Database tables ensured/created.")
    except Exception as e:
        print(f"Error initializing database: {e}")


if __name__ == '__main__':
    # Use env to control debug in local runs; default True for ease during dev
    debug_env = os.environ.get("FLASK_DEBUG", "1")  # set FLASK_DEBUG=0 in production if you run directly
    debug_flag = bool(int(debug_env)) if debug_env.isdigit() else debug_env.lower() in ("true", "1", "yes")
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=debug_flag, host='0.0.0.0', port=port)
