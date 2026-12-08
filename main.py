from flask import Flask, Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from mydatabase import get_model_by_email, update_job_status_on_acceptance, get_active_jobs, get_pending_jobs, get_models_by_category, get_agencies_by_category, insert_model, insert_agency, check_agency_exists, check_model_exists, get_all_jobs, get_all_collaborations, get_all_collaboration_models, get_all_agencies, get_all_models, insert_job, insert_collaboration, insert_collaboration_model, get_model_jobs, get_model_collaborations, get_model_agencies, get_agency_jobs, get_agency_collaborations
from datetime import datetime
from flask_bcrypt import Bcrypt
import os
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

#assigning an object to flask class
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")  #

jobs_bp = Blueprint("jobs", __name__)
subscription = ''
subscription_key = ''
#creating a bcrypt object for password hashing
bcrypt = Bcrypt(app)

@app.route('/')
def home():
    return render_template('index.html')

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('agency_id') or session.get('models_id'):
            return f(*args, **kwargs)
        else:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        
    return decorated_function

@app.route('/register_model', methods=['GET', 'POST'])
def register_model():

    subscription = request.args.get('subscribe', 'free')
    subscription = subscription

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        date_of_birth = request.form['date_of_birth']
        gender = request.form['gender']
        height_cm = request.form['height_cm']
        weight_kg = request.form['weight_kg']
        bust_cm = request.form['bust_cm']
        waist_cm = request.form['waist_cm']
        hips_cm = request.form['hips_cm']
        shoe_size = request.form['shoe_size']
        eye_color = request.form['eye_color']
        hair_color = request.form['hair_color']
        category = request.form['category']
        is_available = request.form['is_available'] == 'true'
        experience_yrs = request.form['experience_yrs']
        rate_per_hour = request.form['rate_per_hour']
        portfolio_url = request.form['portfolio_url']
        profile_photo_url = request.form['profile_photo_url']
        updated_at = datetime.now()
        created_at = datetime.now()

        print('Subscription is', subscription )

        model = check_model_exists(email)
        if not model:
            hashed_password = generate_password_hash(password)
            new_model = (
                first_name, last_name, email, phone, hashed_password,
                date_of_birth, gender, height_cm, weight_kg,
                bust_cm, waist_cm, hips_cm, shoe_size,
                eye_color, hair_color, category, is_available,
                experience_yrs, rate_per_hour, portfolio_url, 
                profile_photo_url, created_at, updated_at, subscription
            )
            new_model_id = insert_model(new_model)
            session.clear()
            session['models_id'] = new_model_id
            flash('Account created successfully.' 'success')
            if subscription.lower() in ['basic', 'pro']:
                return redirect(url_for('checkout'))
            else:
                return redirect(url_for('jobs'))
        else:
            flash('Account already exists.', 'warning')
    return render_template('registermodel.html', subscription = subscription)


@app.route('/register_agency', methods=['GET', 'POST'])
def register_agency():
    subscription = request.args.get('subscribe', 'free')
    subscription = subscription

    subscription_status = request.args.get('subscription_status', 'not_paid')
    subscription_status = subscription_status

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        website = request.form['website']
        address = request.form['address']
        city = request.form['city']
        country = request.form['country']
        agency_type = request.form['agency_type']
        founded_year = request.form['founded_year']
        commission_pct = request.form['commission_pct']
        logo_url = request.form['logo_url']
        instagram_url = request.form['instagram_url']
        total_models = request.form['total_models']
        updated_at = datetime.now()
        created_at = datetime.now()

        print("Subscription is",subscription)           

        agent = check_agency_exists(email)
        if not agent:
            hashed_password = generate_password_hash(password)
            session.clear()
            session['agency_id'] = session.get('id')
            new_agency = (
                name, email, phone, hashed_password, website,
                address, city, country, agency_type, founded_year,
                commission_pct,
                logo_url, instagram_url, created_at, updated_at, total_models, subscription
            )            
            new_agency_id = insert_agency(new_agency)
            session.clear()
            session['agency_id'] = new_agency_id
            flash('Account created successfully.', 'success')
            return redirect(url_for('fetch_statistics'))
        else:
            flash('Account already exists.', 'warning')
    return render_template('registerAgency.html', subscription = subscription)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        agency_exists = check_agency_exists(email)
        model_exists = check_model_exists(email)

        if model_exists and check_password_hash(model_exists.get('password'), password):
            session.clear()
            session['models_id'] = model_exists['id']
            flash('Login successful.', 'success')
            return redirect(url_for('jobs'))
        elif agency_exists and check_password_hash(agency_exists.get('password'), password):
            session.clear()
            session['agency_id'] = agency_exists['id']
            flash('Login successful.', 'success')
            return redirect(url_for('jobs'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/models', methods=['POST', 'GET'])
@login_required
def models_dashboard():
    category = None
    if request.method == 'POST':
        category = request.form.get('category')
    if category:
        models = get_models_by_category(category)
    else:
        models = get_all_models()
    return render_template('models.html', models=models)


@app.route('/add_job', methods=['GET', 'POST'])
@login_required
def add_job():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        agency_id = session.get('agency_id')
        assigned_model_id = request.form['assigned_model_id']
        job_type = request.form['job_type']
        status = request.form['status']
        location = request.form['location']
        city = request.form['city']
        country = request.form['country']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        start_time = request.form['start_time']
        end_time = request.form['end_time']
        rate_per_hour = request.form['rate_per_hour']
        total_hours = request.form['total_hours']
        currency = request.form['currency']
        is_paid = request.form['is_paid']
        gender_required = request.form['gender_required']
        min_height_cm = request.form.get('min_height_cm')
        max_height_cm = request.form.get('max_height_cm')
        category_required = request.form['category_required']
        created_at = datetime.now()
        updated_at = datetime.now()

        new_job = (
            title, description, agency_id, assigned_model_id,
            job_type, status, location, city, country,
            start_date, end_date, start_time, end_time, rate_per_hour,
            total_hours, currency, is_paid, gender_required,
            min_height_cm, max_height_cm, category_required, created_at, updated_at
        )

        insert_job(new_job)
        return redirect(url_for('jobs'))

    return render_template('dashboard.html')

@jobs_bp.route("/jobs/<int:job_id>/respond", methods=["POST"])
@login_required
def respond_to_job(job_id):
    models_id = session.get("models_id")  # however you're tracking the logged-in model
    if not models_id:
        flash("Log in as model to respond to job requests.", 'danger')
        return redirect(url_for("login"))

    response = request.form.get("response")  # "accepted" or "declined"
    if response not in ("accepted", "declined"):
        flash("Invalid response.", 'danger')
        return redirect(url_for("jobs"))

    try:
        update_job_status_on_acceptance(
            job_id=job_id,
            models_id=models_id,
            model_response=response,
        )
        flash(f"Job {response} successfully.", 'success')
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("jobs"))

@app.route('/jobs')
@login_required
def jobs():
    
    is_agent = None
    agency_jobs = []
    active_jobs = []
    model_jobs = []
    pending_jobs = []

    if 'agency_id' in session:
        is_agent = session.get('agency_id')
        agency_jobs = get_agency_jobs(is_agent)
        active_jobs = get_active_jobs(is_agent)
    else:
        model = session.get('models_id')
        model_jobs = get_model_jobs(model)
        pending_jobs = get_pending_jobs(model)        

    job_listings = get_all_jobs()

    return render_template(
        'jobs.html',
        agency_jobs=agency_jobs,
        pending_jobs=pending_jobs,
        active_jobs=active_jobs,
        job_listings=job_listings,
        is_agent=is_agent,
        model_jobs=model_jobs
    )
@app.route('/agency', methods=['POST', "GET"])
@login_required
def agency():
    agency_type = None
    if request.method == 'POST':
        agency_type = request.form.get('agency_type')
    if agency_type:
        agencies = get_agencies_by_category(agency_type)
    else:
        agencies = get_all_agencies()
    print(f"method={request.method}, form={dict(request.form)}, agency_type={agency_type!r}, count={len(agencies)}")
    return render_template('agency.html', agencies=agencies)

@app.route('/dashboard')
@login_required
def fetch_statistics(): 
    agency = None   
    model_jobs = []
    agency_jobs = []

    if session.get('agency_id'):
        agency = session.get('agency_id')
        agency_jobs = get_agency_jobs(agency)
    elif session.get('models_id'):
        model = session.get('models_id')
        model_jobs = get_model_jobs(model)
    else:
        return redirect(url_for('login'))
    models = get_all_models()
    return render_template('dashboard.html', model_jobs=model_jobs, models=models,  agency_jobs=agency_jobs)

@app.route('/pricing')
def pricing():
    return render_template('pricing.html')

@app.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if not session.get('agency_id') and not session.get('models_id'):
        flash('Please log in to change your password.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('change_password.html')

        hashed_password = generate_password_hash(new_password)

        try:
            if session.get('agency_id'):
                cur.execute(
                    'UPDATE agency SET password = %s, updated_at = now() WHERE id = %s',
                    (hashed_password, session.get('agency_id'))
                )
            else:
                cur.execute(
                    'UPDATE models SET password = %s, updated_at = now() WHERE id = %s',
                    (hashed_password, session.get('models_id'))
                )
            conn.commit()
            flash('Password changed successfully.', 'success')
            return redirect(url_for('fetch_statistics'))
        except Exception as e:
            conn.rollback()
            print(f"Error changing password: {e}")
            flash('Something went wrong. Please try again.', 'danger')
            return render_template('change_password.html')

    return render_template('change_password.html')

def format_kenyan_phone(phone_str):   
    cleaned = ''.join(filter(str.isdigit, phone_str))
    if cleaned.startswith("0"):
        return "254" + cleaned[1:]
    elif cleaned.startswith("7") or cleaned.startswith("1"):
        return "254" + cleaned
    elif cleaned.startswith("254"):
        return cleaned
    return cleaned

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    plan = ''
    subscription_key = request.args.get('subscribe', 'basic')  # fallback default
    if session.get('agency_id'):        
        PLAN_MAPPING = {
            "basic": {
                "id": "basic",
                "name": "Basic Agency Account",
                "pricing": {
                    "USD": {"amount": 19.00, "fee": 1.00, "total": 20.00},
                    "KES": {"amount": 2000.00, "fee": 50.00, "total": 2050.00},
                }
            },
            "pro": {
                "id": "pro",
                "name": "Pro Agency Account",
                "pricing": {
                    "USD": {"amount": 49.00, "fee": 2.00, "total": 51.00},
                    "KES": {"amount": 4500.00, "fee": 100.00, "total": 4600.00},
                }
            }
        }
    elif session.get('model_id'):
        PLAN_MAPPING = {
            "basic": {
                "id": "basic",
                "name": "Basic Model Account",
                "pricing": {
                    "USD": {"amount": 19.00, "fee": 1.00, "total": 20.00},
                    "KES": {"amount": 1500.00, "fee": 50.00, "total": 1550.00},
                }
            },
            "pro": {
                "id": "pro",
                "name": "Pro Model Account",
                "pricing": {
                    "USD": {"amount": 49.00, "fee": 2.00, "total": 51.00},
                    "KES": {"amount": 4000.00, "fee": 100.00, "total": 4100.00},
                }
            }
        }

        
    plan = PLAN_MAPPING.get(subscription_key, PLAN_MAPPING['basic'])
    if not plan:
        flash("Invalid subscription selection. Redirecting to plans.", 'danger')
        return redirect(url_for('/'))
    if request.method == 'POST':
            pass       
           
            
    else:
        flash("Invalid payment method selected.")
        return redirect('checkout')
        
    return render_template(
        'checkout.html', 
        subscription=subscription_key, 
        plan=plan
    )

@app.route('/upgrade', methods=['GET', 'POST'])
def upgrade():
    return render_template('upgrade.html')
    
@app.route('/fetch_collaborations')
# @login_required
def fetch_agency_collaborations():
    collaborations = get_agency_collaborations(session['agency_id'])
    return render_template('agency.html', collaborations=collaborations)

@app.route('/fetch_agencies')
# @login_required
def fetch_model_agencies():
    model_agency = get_model_agencies(session['model_id'])
    return render_template('agency.html', model_agency=model_agency)

@app.route('/add_collaboration', methods=['GET', 'POST'])
# @login_required
def add_collaboration():
    if request.method == 'POST':
        # Extract form data
        title = request.form['title']
        description = request.form['description']
        job_id = request.form['job_id']
        agency_id = session['agency_id']  # Assuming the logged-in user is the agency
        collab_type = request.form['collab_type']
        status = request.form['status']
        partner_name = request.form['partner_name']
        partner_email = request.form['partner_email']
        partner_website = request.form['partner_website']
        partner_phone = request.form['partner_phone']
        start_date = request.form['start_date']
        end_date = request.form['end_date']        
        is_paid = request.form['is_paid']
        deal_value = request.form['deal_value']
        commission_pct = request.form['commission_pct']
        commission_amount = request.form['commision_amount']
        currency = request.form['currency']
        contract_url = request.form['contract_url']
        is_signed = request.form['is_signed']
        signed_at = request.form['signed_at']
        created_at = request.form['created_at']
        updated_at = request.form['updated_at']

        # Create a tuple with the collaboration values
        new_collaboration = (title, description, job_id, agency_id, collab_type, status, partner_name, partner_phone, partner_email, partner_website, start_date, end_date, deal_value, commission_pct, commission_amount, is_paid, contract_url, is_signed, signed_at, created_at, updated_at)

        # Insert the collaboration into the database
        insert_collaboration(new_collaboration)
        return redirect(url_for('collaborations'))

    return render_template('dashboard.html') 
    
@app.route('/collaboration_models')
# @login_required
def collaboration_models():
    if request.method == 'POST':
        collaboration_id = request.form['collaboration_id']
        if collaboration_id == session['collaboration_id']:
            model_id = request.form['model_id']
            role = request.form['role']
            fee = request.form['fee']
            new_collaboration_model = (collaboration_id, model_id, role, fee)
            insert_collaboration_model(new_collaboration_model)

            return redirect(url_for('collaboration_models'))
    return render_template('models.html')  # Render the collaboration models page

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)