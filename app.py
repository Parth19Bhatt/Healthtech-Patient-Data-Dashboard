from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from werkzeug.security import generate_password_hash, check_password_hash
import jwt, datetime
from functools import wraps

app = Flask(__name__)
CORS(app)

app.config["SECRET_KEY"] = "supersecretkey"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///health.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --------------------------------------------------
# NOTE: This file defines the Flask application, the
# SQLAlchemy models and the REST endpoints used by the
# React frontend. Inline comments below explain purpose
# of main sections and helper functions.
# --------------------------------------------------
# ---------------------------
# Database Models
# ---------------------------

class User(db.Model):
    # Represents an application user (admin/doctor/nurse/patient)
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password_hash = db.Column(db.String(200))
    role = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Patient(db.Model):
    # Basic patient record. A `name` field was added to show
    # the patient's full name in the frontend directory/profile.
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    village_code = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Encounter(db.Model):
    # Encounter: a single visit/consultation record for a patient
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"))
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    treatment = db.Column(db.Text)
    encounter_date = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"))

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    action = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)

# ---------------------------
# Auth Decorators
# ---------------------------

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Expect the frontend to send the token as the Authorization header
        token = request.headers.get("Authorization")

        if not token:
            return jsonify({"message": "Token required"}), 401

        try:
            # decode token and load user from DB
            data = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            current_user = User.query.get(data["id"])
        except Exception:
            # any decode / lookup error results in a 403
            return jsonify({"message": "Invalid token"}), 403

        return f(current_user, *args, **kwargs)
    return decorated


def role_required(*roles):
    def wrapper(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            # Prevent access when current user's role is not allowed
            if current_user.role not in roles:
                return jsonify({"error": "Access denied"}), 403
            return f(current_user, *args, **kwargs)
        return decorated
    return wrapper

# ---------------------------
# Authentication Endpoints
# ---------------------------

@app.route("/auth/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    role = data.get("role", "patient")
    
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    
    if role not in ["admin", "patient", "nurse", "doctor"]:
        return jsonify({"error": "Invalid role"}), 400
    
    existing = User.query.filter_by(username=username).first()
    if existing:
        return jsonify({"error": "Username already exists"}), 409
    
    user = User(username=username, password_hash=generate_password_hash(password), role=role)
    db.session.add(user)
    db.session.commit()
    
    return jsonify({"message": "User registered successfully", "id": user.id}), 201

@app.route("/auth/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(username=data["username"]).first()

    if not user or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    token = jwt.encode(
        {"id": user.id, "role": user.role, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=12)},
        app.config["SECRET_KEY"]
    )

    return jsonify({"token": token, "role": user.role, "username": user.username})

# ---------------------------
# Patient Endpoints
# ---------------------------

@app.route("/patients", methods=["POST"])
@token_required
@role_required("nurse", "doctor", "admin")
def create_patient(current_user):
    data = request.json
    # Create a new Patient record. `name` is optional on the backend,
    # but frontend client-side validation requires it by default.
    patient = Patient(name=data.get("name"), age=data["age"], gender=data["gender"], village_code=data["village_code"])
    db.session.add(patient)
    db.session.commit()

    return jsonify({"message": "Patient created", "id": patient.id})

@app.route("/patients", methods=["GET"])
@token_required
@role_required("nurse", "doctor", "admin")
def list_patients(current_user):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str)
    
    query = Patient.query
    if search:
        query = query.filter(Patient.village_code.ilike(f"%{search}%"))
    
    paginated = query.paginate(page=page, per_page=per_page)
    # Return minimal patient payload for the directory table
    patients = [{
        "id": p.id,
        "name": p.name,
        "age": p.age,
        "gender": p.gender,
        "village_code": p.village_code,
        "created_at": p.created_at.isoformat() if p.created_at else None
    } for p in paginated.items]
    
    return jsonify({
        "patients": patients,
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page
    })

@app.route("/patients/<int:id>", methods=["GET"])
@token_required
@role_required("nurse", "doctor", "admin")
def get_patient(current_user, id):
    patient = Patient.query.get(id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
    
    # Fetch encounter history for the profile view
    encounters = Encounter.query.filter_by(patient_id=id).all()
    return jsonify({
        "id": patient.id,
        "name": patient.name,
        "age": patient.age,
        "gender": patient.gender,
        "village_code": patient.village_code,
        "created_at": patient.created_at.isoformat() if patient.created_at else None,
        "encounters": [{
            "id": e.id,
            "symptoms": e.symptoms,
            "diagnosis": e.diagnosis,
            "treatment": e.treatment,
            "encounter_date": e.encounter_date.isoformat() if e.encounter_date else None
        } for e in encounters]
    })

# ---------------------------
# Encounter Endpoints
# ---------------------------

@app.route("/encounters", methods=["POST"])
@token_required
@role_required("nurse", "doctor")
def create_encounter(current_user):
    data = request.json
    encounter = Encounter(
        patient_id=data["patient_id"],
        symptoms=data["symptoms"],
        diagnosis=data["diagnosis"],
        treatment=data["treatment"],
        encounter_date=datetime.datetime.utcnow(),
        created_by=current_user.id
    )
    db.session.add(encounter)
    db.session.commit()

    return jsonify({"message": "Encounter recorded", "id": encounter.id})

@app.route("/encounters", methods=["GET"])
@token_required
@role_required("nurse", "doctor", "admin")
def list_encounters(current_user):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    patient_id = request.args.get('patient_id', None, type=int)
    
    query = Encounter.query
    if patient_id:
        query = query.filter_by(patient_id=patient_id)
    
    paginated = query.paginate(page=page, per_page=per_page)
    encounters = [{
        "id": e.id,
        "patient_id": e.patient_id,
        "symptoms": e.symptoms,
        "diagnosis": e.diagnosis,
        "treatment": e.treatment,
        "encounter_date": e.encounter_date.isoformat() if e.encounter_date else None,
        "created_by": e.created_by
    } for e in paginated.items]
    
    return jsonify({
        "encounters": encounters,
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page
    })


@app.route("/encounters/<int:id>", methods=["GET"])
@token_required
@role_required("doctor", "admin")
def get_encounter(current_user, id):
    encounter = Encounter.query.get(id)
    if not encounter:
        return jsonify({"error": "Not found"}), 404
    return jsonify({
        "id": encounter.id,
        "patient_id": encounter.patient_id,
        "symptoms": encounter.symptoms,
        "diagnosis": encounter.diagnosis,
        "treatment": encounter.treatment,
    })


# ---------------------------
# Analytics Endpoints
# ---------------------------

@app.route("/analytics/disease_trends", methods=["GET"])
@token_required
@role_required("admin")
def trends(current_user):
    results = db.session.execute(text("""
        SELECT diagnosis, COUNT(*) AS count
        FROM encounter
        GROUP BY diagnosis
    """)).fetchall()

    trends = {row[0]: row[1] for row in results}
    return jsonify(trends)


# ---------------------------
# Init Database
# ---------------------------

def create_tables():
    with app.app_context():
        db.create_all()
        # Ensure `name` column exists on patient table for older databases
        try:
            cols = [row[1] for row in db.session.execute(text("PRAGMA table_info(patient)")).fetchall()]
            if 'name' not in cols:
                db.session.execute(text("ALTER TABLE patient ADD COLUMN name VARCHAR(120)"))
                db.session.commit()
        except Exception:
            # If pragma/alter fails for any reason, ignore - create_demo_data can reseed
            pass

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
