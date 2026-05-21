import os
import re
import io
import json
import sqlite3
import time
import uuid
from datetime import datetime, timedelta
from threading import Lock
import openai
import numpy as np
from functools import lru_cache
from flask import g
import drivelegal_ai

import bcrypt
import pytesseract
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, get_jwt, get_jwt_identity, jwt_required
from PIL import Image

load_dotenv()

TESSERACT_CMD = os.getenv("TESSERACT_CMD")
if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "drivelegal-secret-2026")
DB_PATH = os.path.join(os.path.dirname(__file__), "drivelegal.db")
DATA_PATH = os.path.join(os.path.dirname(__file__), "traffic_laws.json")

static_folder = "frontend"
dist_folder = os.path.join(static_folder, "dist")
if os.path.exists(dist_folder):
    serve_folder = dist_folder
else:
    serve_folder = static_folder

app = Flask(__name__, static_folder=serve_folder, static_url_path="")
app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=4)
CORS(app, resources={r"/api/*": {"origins": "*"}})
jwt = JWTManager(app)

# Import and register authentication routes
try:
    from auth_routes import auth_bp
    app.register_blueprint(auth_bp)
except ImportError:
    print("Warning: Authentication routes not available yet")

SESSION_STORE = {}
SESSION_LOCK = Lock()
RATE_LIMIT_STORE = {}
RATE_LOCK = Lock()
TOKEN_BLOCKLIST = set()
MAX_HISTORY = 6
RATE_LIMIT_PER_MIN = 30
RATE_LIMIT_PER_SESSION = 20


def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def row_to_dict(row):
    return {k: row[k] for k in row.keys()} if row else None


def query_user(user_id: str):
    conn = get_db_connection()
    row = conn.execute("SELECT id, user_id, name, role, password_hash FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def create_user(user_id: str, name: str, role: str, password: str):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO users (user_id, name, role, password_hash) VALUES (?, ?, ?, ?)",
        (user_id, name, role, hash_password(password)),
    )
    conn.commit()
    conn.close()


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS query_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            session_id TEXT,
            user_id TEXT,
            query TEXT NOT NULL,
            intent TEXT,
            result_count INTEGER,
            source TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

    if not query_user("admin01"):
        create_user("officer01", "Officer Aria", "Traffic Officer", "Officer@2026!")
        create_user("public01", "Citizen Naveen", "Public User", "Public@2026!")
        create_user("admin01", "Admin Sangeeta", "Admin", "Admin@2026!")
        create_user("emergency01", "Dispatch Riya", "Emergency Control Staff", "Emergency@2026!")


def load_legal_database():
    if not os.path.exists(DATA_PATH):
        return []
    with open(DATA_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)

LEGAL_DATABASE = load_legal_database()


# Lazy semantic index build (uses OpenAI embeddings via drivelegal_ai)
def semantic_search_db(query: str, top_k: int = 5):
    try:
        results = drivelegal_ai.semantic_search(LEGAL_DATABASE, query, top_k=top_k)
        # results is list of (score, entry)
        return [entry for score, entry in results]
    except Exception:
        return []


def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def search_legal_database(query: str, max_results: int = 5):
    if not query:
        return []
    normalized = normalize_text(query)
    tokens = normalized.split()
    scored = []

    for entry in LEGAL_DATABASE:
        score = 0
        entry_text = normalize_text(
            " ".join([
                entry.get("violation_name", ""),
                entry.get("law_name", ""),
                entry.get("description", ""),
                entry.get("section_number", ""),
                entry.get("keywords", "") if isinstance(entry.get("keywords"), str) else " ".join(entry.get("keywords", [])),
            ])
        )

        if entry.get("section_number") and entry["section_number"].lower() in normalized:
            score += 20
        if entry.get("violation_name") and normalize_text(entry["violation_name"]).replace(" ", "") in normalized.replace(" ", ""):
            score += 16
        if any(keyword in normalized for keyword in entry.get("keywords", [])):
            score += 12
        for token in tokens:
            if token and token in entry_text:
                score += 2
        if entry.get("law_name") and normalize_text(entry["law_name"]).split()[0] in tokens:
            score += 4

        if score > 0:
            scored.append((score, entry))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [entry for _, entry in scored[:max_results]]


def determine_intent(query: str):
    q = query.lower()
    if "fine" in q or "penalty" in q or "challan" in q:
        return "fine_query"
    if "section" in q or "motor vehicle" in q or "law" in q:
        return "law_reference"
    if "safety" in q or "accident" in q or "what to do" in q:
        return "safety_advice"
    return "general_query"


def require_role(role_name: str):
    def _checker():
        claims = get_jwt()
        if not claims or claims.get("role") != role_name:
            return False
        return True
    return _checker


def log_query(session_id: str, user_id: str, query: str, intent: str, result_count: int, source: str):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO query_logs (created_at, session_id, user_id, query, intent, result_count, source) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (datetime.utcnow().isoformat(), session_id, user_id, query, intent, result_count, source),
    )
    conn.commit()
    conn.close()


def build_structured_response(entry: dict, language: str = "en") -> dict:
    response = {
        "Violation": entry.get("violation_name"),
        "Fine Amount": entry.get("fine_amount"),
        "Law": entry.get("law_name"),
        "Section": entry.get("section_number"),
        "Description": entry.get("description"),
        "Punishment": entry.get("punishment"),
        "Safety Advice": entry.get("safety_advice"),
        "Risk Level": entry.get("risk_category"),
        "Repeat Offense Consequence": entry.get("repeat_offense_fine"),
        "State Variation": entry.get("state_variation"),
        "Challan Type": entry.get("challan_type"),
    }
    if language != "en":
        response["Language"] = "Hindi" if language == "hi" else "Tamil" if language == "ta" else language
    return response


def render_answer_text(entry: dict, language: str = "en") -> str:
    structured = build_structured_response(entry, language)
    lines = []
    for label, value in structured.items():
        if value:
            lines.append(f"{label}: {value}")
    return "\n\n".join(lines)


def localize_response(answer: str, language: str):
    if language == "hi":
        return f"[Hindi] {answer}"
    if language == "ta":
        return f"[Tamil] {answer}"
    return answer


def parse_challan_text(text: str) -> dict:
    result = {
        "raw_text": text,
        "fine_amount": None,
        "vehicle_number": None,
        "violation_type": None,
        "law_section": None,
        "authenticity": "unknown",
    }

    m = re.search(r"(?:Rs\.?\s*)?(\d{2,6})", text)
    if m:
        result["fine_amount"] = int(m.group(1))

    m = re.search(r"([A-Z]{2}[ -]?[0-9]{1,2}[ -]?[A-Z]{1,3}[ -]?[0-9]{1,4})", text)
    if m:
        result["vehicle_number"] = m.group(1)

    if "helmet" in text.lower():
        result["violation_type"] = "No Helmet"
    elif "triple" in text.lower() or "three" in text.lower():
        result["violation_type"] = "Triple Riding"
    elif "speed" in text.lower():
        result["violation_type"] = "Overspeeding"

    m = re.search(r"section\s*(\d{1,4})", text.lower())
    if m:
        result["law_section"] = m.group(1)

    if any(k in text.lower() for k in ("challan", "e-challan", "traffic police", "issued by")):
        result["authenticity"] = "likely_authentic"
    elif result["fine_amount"] or result["vehicle_number"]:
        result["authenticity"] = "possible_authentic"

    return result


@jwt.token_in_blocklist_loader
def check_if_token_revoked(jwt_header, jwt_payload):
    return jwt_payload["jti"] in TOKEN_BLOCKLIST


def _now_minute():
    return int(time.time() // 60)


def sanitize_text(text: str) -> str:
    text = re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[REDACTED_EMAIL]", text)
    text = re.sub(r"\+?\d[\d \-]{6,}\d", "[REDACTED_PHONE]", text)
    text = re.sub(r"[A-Z]{2}[ -]?[0-9]{1,2}[ -]?[A-Z]{1,3}[ -]?[0-9]{1,4}", "[REDACTED_VEHICLE]", text)
    return text


def check_rate_limit(ip: str, session_id: str = None) -> (bool, str):
    now_min = _now_minute()
    with RATE_LOCK:
        key_ip = f"ip:{ip}:{now_min}"
        RATE_LIMIT_STORE.setdefault(key_ip, 0)
        if RATE_LIMIT_STORE[key_ip] >= RATE_LIMIT_PER_MIN:
            return False, "IP rate limit exceeded"
        RATE_LIMIT_STORE[key_ip] += 1

        if session_id:
            key_sess = f"sess:{session_id}:{now_min}"
            RATE_LIMIT_STORE.setdefault(key_sess, 0)
            if RATE_LIMIT_STORE[key_sess] >= RATE_LIMIT_PER_SESSION:
                return False, "Session rate limit exceeded"
            RATE_LIMIT_STORE[key_sess] += 1

    return True, "ok"


def append_session_message(session_id: str, role: str, content: str):
    with SESSION_LOCK:
        if session_id not in SESSION_STORE:
            SESSION_STORE[session_id] = []
        SESSION_STORE[session_id].append({"role": role, "content": content, "time": time.time()})
        if len(SESSION_STORE[session_id]) > MAX_HISTORY * 2:
            SESSION_STORE[session_id] = SESSION_STORE[session_id][-MAX_HISTORY * 2 :]


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "time": datetime.utcnow().isoformat()})


@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    body = request.get_json(force=True)
    user_id = body.get("user_id", "").strip()
    password = body.get("password", "")
    role = body.get("role", "Traffic Officer").strip()

    if not user_id or not password or not role:
        return jsonify({"error": "User ID, password and role are required."}), 400

    user = query_user(user_id)
    # Provide detailed debug logging for failed attempts (no passwords logged)
    if not user:
        app.logger.warning(f"Login failed: user not found user_id={user_id} ip={request.remote_addr}")
        return jsonify({"error": "Invalid credentials or unauthorized role."}), 401
    if user["role"] != role:
        app.logger.warning(f"Login failed: role mismatch user_id={user_id} expected={user['role']} got={role} ip={request.remote_addr}")
        return jsonify({"error": "Invalid credentials or unauthorized role."}), 401
    if not verify_password(password, user["password_hash"]):
        app.logger.warning(f"Login failed: password verification failed for user_id={user_id} ip={request.remote_addr}")
        return jsonify({"error": "Invalid credentials or unauthorized role."}), 401

    token = create_access_token(identity=user_id, additional_claims={"role": role, "name": user["name"]})
    return jsonify({
        "token": token,
        "user": {"user_id": user["user_id"], "name": user["name"], "role": user["role"]},
    })


@app.route("/api/auth/profile")
@jwt_required()
def auth_profile():
    identity = get_jwt_identity()
    user = query_user(identity)
    if not user:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": {"user_id": user["user_id"], "name": user["name"], "role": user["role"]}})


@app.route("/api/auth/logout", methods=["POST"])
@jwt_required()
def auth_logout():
    token = get_jwt()
    TOKEN_BLOCKLIST.add(token["jti"])
    return jsonify({"message": "Logged out successfully."})


@app.route("/api/overview")
@jwt_required()
def overview():
    data = {
        "total_violations": 15218,
        "active_challans": 524,
        "safety_index": 78.9,
        "incident_reports": 34,
        "risk_level": "Moderate",
        "hotspots": [
            {"label": "Sector 18", "status": "High congestion", "severity": "critical"},
            {"label": "Bridge X", "status": "Collision risk", "severity": "warning"},
            {"label": "East Gate", "status": "Heavy traffic", "severity": "elevated"},
        ],
        "law_updates": [
            {"title": "Helmet compliance tightened", "detail": "Fines raised to Rs. 300-500 for two-wheel riders."},
            {"title": "Overspeed penalties updated", "detail": "New smart cameras to enforce speed limits."},
            {"title": "Emergency lane clearance", "detail": "AI dispatch system now prioritizes ambulance corridors."},
        ],
        "safety_score": 92,
        "traffic_density": 87,
    }
    return jsonify(data)


@app.route("/api/alerts")
def alerts():
    demo = [
        {"id": 1, "type": "Accident", "severity": "High", "location": "Sector 12", "time": "5m ago"},
        {"id": 2, "type": "Congestion", "severity": "Medium", "location": "Ring Road", "time": "10m ago"},
        {"id": 3, "type": "Roadblock", "severity": "Low", "location": "Bridge X", "time": "1h ago"},
    ]
    return jsonify({"alerts": demo})


@app.route("/api/analytics")
def analytics():
    data = {
        "total_violations": 12458,
        "active_challans": 412,
        "safety_index": 72.4,
        "violations_by_area": {
            "Downtown": 3210,
            "East Side": 2100,
            "Airport Road": 1840,
        },
        "monthly_trend": [
            {"month": "Jan", "violations": 1200},
            {"month": "Feb", "violations": 980},
            {"month": "Mar", "violations": 1400},
        ],
        "risk_prediction": "Stable but watch high-risk intersections during peak hours.",
    }
    return jsonify(data)


@app.route("/api/emergency")
def emergency():
    contacts = [
        {"type": "police", "name": "Central Police Station", "phone": "+911112223334", "lat": 12.9716, "lng": 77.5946},
        {"type": "ambulance", "name": "City Ambulance Service", "phone": "+911199988877", "lat": 12.9721, "lng": 77.5950},
        {"type": "hospital", "name": "Trauma Care Hospital", "phone": "+911144556677", "lat": 12.9700, "lng": 77.5930},
    ]
    return jsonify({"contacts": contacts})


@app.route("/api/challan/scan", methods=["POST"])
@jwt_required()
def challan_scan():
    if "image" not in request.files:
        return jsonify({"error": "No image file uploaded."}), 400

    file = request.files["image"]
    try:
        image = Image.open(file.stream).convert("RGB")
        raw_text = pytesseract.image_to_string(image)
        parsed = parse_challan_text(raw_text)
        parsed["validity"] = "valid" if parsed["authenticity"] != "unknown" else "suspected_fake"
        parsed["scan_time"] = datetime.utcnow().isoformat()
        return jsonify(parsed)
    except Exception as exc:
        return jsonify({"error": "Unable to scan the challan image.", "detail": str(exc)}), 500


@app.route("/api/ai-assistant", methods=["POST"])
@jwt_required()
def ai_assistant():
    body = request.get_json(force=True)
    question = body.get("question", "")
    language = body.get("language", "en")
    session_id = body.get("session_id")
    user_identity = get_jwt_identity()

    ip = request.remote_addr or "unknown"
    ok, msg = check_rate_limit(ip, session_id)
    if not ok:
        return jsonify({"error": msg}), 429

    if not question or len(question.strip()) < 3:
        return jsonify({"error": "Question too short"}), 400

    if not session_id:
        session_id = str(uuid.uuid4())

    append_session_message(session_id, "user", question)
    intent = determine_intent(question)
    # First try fast lexical search
    matches = search_legal_database(question)
    # If lexical search fails, try semantic search using embeddings
    if not matches:
        sem_matches = semantic_search_db(question, top_k=5)
        if sem_matches:
            matches = sem_matches
    source = "knowledge_base"
    structured = None

    if matches:
        top_match = matches[0]
        structured = build_structured_response(top_match, language)
        answer_text = render_answer_text(top_match, language)
    else:
        # As a fallback, call the secure AI proxy (if configured) to provide an informed answer
        if OPENAI_API_KEY:
            system_prompt = (
                "You are DriveLegal, an expert Indian traffic law advisor for citizens and government staff. "
                "Answer precisely, cite relevant Motor Vehicles Act sections, fines, and provide safety advice. "
                "If unsure, recommend official RTO or police contact."
            )
            try:
                resp = drivelegal_ai.ai_chat_proxy(system_prompt, question)
                answer_text = resp.get("text")
            except Exception:
                answer_text = (
                    "I could not find a direct statutory match in the traffic law database. "
                    "Please refine your query with a specific violation, section number, or fine category."
                )
        else:
            answer_text = (
                "I could not find a direct statutory match in the traffic law database. "
                "Please refine your query with a specific violation, section number, or fine category."
            )

    append_session_message(session_id, "assistant", answer_text)
    log_query(session_id, user_identity, question, intent, len(matches), source)

    return jsonify(
        {
            "answer": localize_response(answer_text, language),
            "structured_response": structured,
            "session_id": session_id,
            "source": source,
            "matches": [
                {
                    "violation_name": item.get("violation_name"),
                    "fine_amount": item.get("fine_amount"),
                    "section_number": item.get("section_number"),
                    "law_name": item.get("law_name"),
                }
                for item in matches[:3]
            ],
        }
    )


@app.route("/api/ai-proxy", methods=["POST"])
@jwt_required()
def ai_proxy():
    body = request.get_json(force=True)
    prompt = body.get("prompt", "")
    language = body.get("language", "en")
    if not prompt or len(prompt.strip()) < 3:
        return jsonify({"error": "Prompt too short"}), 400
    if not OPENAI_API_KEY:
        return jsonify({"error": "AI backend not configured"}), 503

    system_prompt = (
        "DriveLegal — Government-grade Indian traffic law AI assistant. "
        "Provide structured legal responses with sections, fines, safety advice, and references. "
        "Prefer citing the Motor Vehicles Act, 1988 and relevant state variations."
    )
    try:
        resp = drivelegal_ai.ai_chat_proxy(system_prompt, prompt)
        text = resp.get("text")
        return jsonify({"answer": localize_response(text, language), "raw": resp.get("raw")})
    except Exception as exc:
        return jsonify({"error": "AI proxy error", "detail": str(exc)}), 500


@app.route("/api/legal/semantic-search")
@jwt_required()
def legal_semantic_search():
    q = request.args.get("q", "")
    if not q:
        return jsonify({"error": "Query required"}), 400
    results = semantic_search_db(q, top_k=10)
    return jsonify({"query": q, "results": results})


@app.route("/api/calculate-fine", methods=["POST"])
@jwt_required()
def calculate_fine():
    body = request.get_json(force=True)
    violation = body.get("violation")
    section = body.get("section")
    state = body.get("state")
    repeat = int(body.get("repeat_offenses", 0) or 0)

    # Find entry by section or violation
    entry = None
    if section:
        for e in LEGAL_DATABASE:
            if e.get("section_number") and str(e.get("section_number")).strip() == str(section).strip():
                entry = e
                break
    if not entry and violation:
        for e in LEGAL_DATABASE:
            if e.get("violation_name") and violation.lower() in e.get("violation_name").lower():
                entry = e
                break

    if not entry:
        return jsonify({"error": "Violation or section not found in database."}), 404

    base = entry.get("fine_amount") or 0
    repeat_amt = entry.get("repeat_offense_fine") or 0
    # If repeat specified, increase by repeat_amt per repeat or by percentage
    total = base + repeat * int(repeat_amt or (base * 0.5))

    # State variation override
    if state and isinstance(entry.get("state_variation"), dict):
        sv = entry.get("state_variation").get(state.upper())
        if sv:
            total = sv.get("fine_amount", total)

    severity = entry.get("risk_category", "Medium")
    return jsonify({
        "violation": entry.get("violation_name"),
        "base_fine": base,
        "repeat_offenses": repeat,
        "calculated_total": total,
        "risk_level": severity,
    })


@app.route("/api/admin/update-law", methods=["POST"])
@jwt_required()
def admin_update_law():
    identity = get_jwt_identity()
    claims = get_jwt()
    if claims.get("role") != "Admin":
        return jsonify({"error": "Admin role required."}), 403

    body = request.get_json(force=True)
    entry = body.get("entry")
    if not entry or not isinstance(entry, dict):
        return jsonify({"error": "Entry dict required."}), 400

    # Append to JSON datasource and reload
    LEGAL_DATABASE.append(entry)
    try:
        with open(DATA_PATH, "w", encoding="utf-8") as fh:
            json.dump(LEGAL_DATABASE, fh, ensure_ascii=False, indent=2)
    except Exception as exc:
        return jsonify({"error": "Failed to persist entry", "detail": str(exc)}), 500

    return jsonify({"message": "Entry added", "entry": entry})


@app.route("/api/legal/search")
@jwt_required()
def legal_search():
    query = request.args.get("q", "")
    if not query:
        return jsonify({"error": "Query is required."}), 400
    matches = search_legal_database(query, max_results=10)
    return jsonify(
        {
            "query": query,
            "results": [
                {
                    "violation_name": item.get("violation_name"),
                    "fine_amount": item.get("fine_amount"),
                    "section_number": item.get("section_number"),
                    "law_name": item.get("law_name"),
                    "description": item.get("description"),
                    "risk_category": item.get("risk_category"),
                }
                for item in matches
            ],
        }
    )


@app.route("/")
def index_root():
    app.logger.info(f"Serving index from {app.static_folder}")
    return send_from_directory(app.static_folder, "index.html")


@app.route("/<path:path>")
def catch_all(path):
    if path.startswith("api/"):
        return jsonify({"error": "Not found."}), 404
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)



