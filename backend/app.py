"""
TalentMatch Pro - Backend (Flask)
Main application file with all API routes

Flask also serves the frontend HTML/CSS/JS files directly,
so only ONE command is needed to run the entire project.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
import json
from datetime import datetime

# ─── Paths ────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))   # /backend
ROOT_DIR    = os.path.join(BASE_DIR, '..')                 # /talentmatch-pro
FRONTEND_DIR = os.path.join(ROOT_DIR, 'frontend')

# Tell Flask where static files (css/js) and templates (html) live
app = Flask(__name__,
            static_folder=os.path.join(ROOT_DIR, 'frontend'),
            static_url_path='/frontend')
CORS(app)

# ─── Serve Frontend Pages ─────────────────────────────────────

@app.route('/')
def home():
    """Serve the main dashboard."""
    return send_from_directory(ROOT_DIR, 'index.html')

@app.route('/pages/<path:filename>')
def serve_pages(filename):
    """Serve any HTML page under frontend/pages/."""
    return send_from_directory(os.path.join(FRONTEND_DIR, 'pages'), filename)

# ─── Database path ────────────────────────────────────────────
DB_PATH = os.path.join(ROOT_DIR, 'database', 'talentmatch.db')


# ─── Database helper ──────────────────────────────────────────
def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    return conn


def init_db():
    """Initialize the database with schema."""
    conn = get_db()
    cursor = conn.cursor()

    # Create resource_requests table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resource_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            required_role TEXT NOT NULL,
            project_duration TEXT NOT NULL,
            start_date TEXT NOT NULL,
            num_resources INTEGER NOT NULL,
            keywords TEXT NOT NULL,
            job_description TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create candidates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            skills TEXT NOT NULL,
            experience INTEGER NOT NULL,
            status TEXT DEFAULT 'available',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create selections table (which candidate was selected for which request)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS selections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL,
            candidate_id INTEGER NOT NULL,
            selected_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (request_id) REFERENCES resource_requests(id),
            FOREIGN KEY (candidate_id) REFERENCES candidates(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully.")


# ─── JD Generator ────────────────────────────────────────────
def generate_job_description(role, duration, start_date, num_resources, keywords):
    """
    Generate a structured Job Description using template-based logic.
    Keywords are used to build responsibilities and requirements sections.
    """
    keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]

    responsibilities = "\n".join([f"  • Work on {kw} related tasks and deliverables" for kw in keyword_list])
    requirements = "\n".join([f"  • Proficiency in {kw}" for kw in keyword_list])

    jd = f"""
════════════════════════════════════════════
         JOB DESCRIPTION
════════════════════════════════════════════

Role            : {role}
Duration        : {duration}
Start Date      : {start_date}
Openings        : {num_resources}

────────────────────────────────────────────
 ABOUT THE ROLE
────────────────────────────────────────────
We are looking for a talented {role} to join our team.
The ideal candidate will bring expertise in {', '.join(keyword_list[:3]) if keyword_list else 'the required domain'}.

────────────────────────────────────────────
 KEY RESPONSIBILITIES
────────────────────────────────────────────
{responsibilities if responsibilities else '  • As per project requirements'}

────────────────────────────────────────────
 REQUIRED SKILLS & QUALIFICATIONS
────────────────────────────────────────────
{requirements if requirements else '  • Skills as defined by project'}
  • Strong communication and collaboration skills
  • Ability to work in a fast-paced environment

────────────────────────────────────────────
 KEYWORDS / TECH STACK
────────────────────────────────────────────
  {', '.join(keyword_list)}

════════════════════════════════════════════
""".strip()

    return jd


# ─── Matching Logic ───────────────────────────────────────────
def calculate_match(jd_keywords, candidate_skills):
    """
    Calculate the match percentage between JD keywords and candidate skills.
    Simple keyword matching: count how many JD keywords appear in candidate skills.
    """
    # Normalize: lowercase and strip
    jd_kws = set(kw.strip().lower() for kw in jd_keywords.split(',') if kw.strip())
    cand_skills = set(sk.strip().lower() for sk in candidate_skills.split(',') if sk.strip())

    if not jd_kws:
        return 0

    # Count matches (also check partial matches)
    matched = 0
    for jd_kw in jd_kws:
        for skill in cand_skills:
            if jd_kw in skill or skill in jd_kw:
                matched += 1
                break  # Count each JD keyword only once

    match_pct = round((matched / len(jd_kws)) * 100)
    return match_pct


# ══════════════════════════════════════════════════════════════
#   API ROUTES
# ══════════════════════════════════════════════════════════════

# ─── Dashboard Stats ──────────────────────────────────────────
@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    """Return total, fulfilled and pending request counts."""
    conn = get_db()
    cursor = conn.cursor()

    total = cursor.execute('SELECT COUNT(*) FROM resource_requests').fetchone()[0]
    fulfilled = cursor.execute("SELECT COUNT(*) FROM resource_requests WHERE status='fulfilled'").fetchone()[0]
    pending = cursor.execute("SELECT COUNT(*) FROM resource_requests WHERE status='pending'").fetchone()[0]
    total_candidates = cursor.execute('SELECT COUNT(*) FROM candidates').fetchone()[0]

    conn.close()
    return jsonify({
        'total_requests': total,
        'fulfilled_requests': fulfilled,
        'pending_requests': pending,
        'total_candidates': total_candidates
    })


# ─── Resource Requests ────────────────────────────────────────
@app.route('/api/requests', methods=['GET'])
def get_requests():
    """Get all resource requests."""
    conn = get_db()
    cursor = conn.cursor()
    rows = cursor.execute('SELECT * FROM resource_requests ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route('/api/requests', methods=['POST'])
def create_request():
    """Create a new resource request."""
    data = request.get_json()

    # Validate required fields
    required = ['project_name', 'required_role', 'project_duration', 'start_date', 'num_resources', 'keywords']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Missing field: {field}'}), 400

    # Auto-generate JD
    jd = generate_job_description(
        role=data['required_role'],
        duration=data['project_duration'],
        start_date=data['start_date'],
        num_resources=data['num_resources'],
        keywords=data['keywords']
    )

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO resource_requests 
        (project_name, required_role, project_duration, start_date, num_resources, keywords, job_description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['project_name'], data['required_role'], data['project_duration'],
        data['start_date'], data['num_resources'], data['keywords'], jd
    ))
    request_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({'message': 'Request created successfully', 'id': request_id, 'job_description': jd}), 201


@app.route('/api/requests/<int:req_id>', methods=['GET'])
def get_request(req_id):
    """Get a single resource request by ID."""
    conn = get_db()
    row = conn.execute('SELECT * FROM resource_requests WHERE id=?', (req_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'Request not found'}), 404
    return jsonify(dict(row))


# ─── Generate JD (standalone endpoint) ───────────────────────
@app.route('/api/generate-jd', methods=['POST'])
def generate_jd():
    """Generate a JD without saving a request (preview mode)."""
    data = request.get_json()
    jd = generate_job_description(
        role=data.get('required_role', 'Developer'),
        duration=data.get('project_duration', 'TBD'),
        start_date=data.get('start_date', 'TBD'),
        num_resources=data.get('num_resources', 1),
        keywords=data.get('keywords', '')
    )
    return jsonify({'job_description': jd})


# ─── Candidates ───────────────────────────────────────────────
@app.route('/api/candidates', methods=['GET'])
def get_candidates():
    """Get all candidates."""
    conn = get_db()
    rows = conn.execute('SELECT * FROM candidates ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route('/api/candidates', methods=['POST'])
def add_candidate():
    """Add a new candidate profile."""
    data = request.get_json()

    required = ['name', 'skills', 'experience']
    for field in required:
        if data.get(field) is None:
            return jsonify({'error': f'Missing field: {field}'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO candidates (name, skills, experience)
        VALUES (?, ?, ?)
    ''', (data['name'], data['skills'], data['experience']))
    candidate_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({'message': 'Candidate added successfully', 'id': candidate_id}), 201


@app.route('/api/candidates/<int:cand_id>', methods=['DELETE'])
def delete_candidate(cand_id):
    """Delete a candidate."""
    conn = get_db()
    conn.execute('DELETE FROM candidates WHERE id=?', (cand_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Candidate deleted'})


# ─── Matching ─────────────────────────────────────────────────
@app.route('/api/match/<int:req_id>', methods=['GET'])
def match_candidates(req_id):
    """
    Match candidates to a request based on keyword overlap.
    Returns candidates sorted by match percentage (highest first).
    """
    conn = get_db()

    # Get the request
    req = conn.execute('SELECT * FROM resource_requests WHERE id=?', (req_id,)).fetchone()
    if not req:
        conn.close()
        return jsonify({'error': 'Request not found'}), 404

    req = dict(req)
    keywords = req['keywords']

    # Get all available candidates
    candidates = conn.execute("SELECT * FROM candidates WHERE status='available'").fetchall()
    conn.close()

    results = []
    for cand in candidates:
        cand = dict(cand)
        match_pct = calculate_match(keywords, cand['skills'])
        results.append({
            'id': cand['id'],
            'name': cand['name'],
            'skills': cand['skills'],
            'experience': cand['experience'],
            'match_percentage': match_pct
        })

    # Sort by match percentage descending
    results.sort(key=lambda x: x['match_percentage'], reverse=True)

    return jsonify({
        'request': req,
        'matches': results
    })


# ─── Select Candidate ─────────────────────────────────────────
@app.route('/api/select', methods=['POST'])
def select_candidate():
    """
    PM selects a candidate for a request.
    Marks the request as fulfilled and records the selection.
    """
    data = request.get_json()
    req_id = data.get('request_id')
    cand_id = data.get('candidate_id')

    if not req_id or not cand_id:
        return jsonify({'error': 'Missing request_id or candidate_id'}), 400

    conn = get_db()
    cursor = conn.cursor()

    # Record the selection
    cursor.execute('''
        INSERT INTO selections (request_id, candidate_id) VALUES (?, ?)
    ''', (req_id, cand_id))

    # Mark the request as fulfilled
    cursor.execute("UPDATE resource_requests SET status='fulfilled' WHERE id=?", (req_id,))

    # Mark the candidate as allocated
    cursor.execute("UPDATE candidates SET status='allocated' WHERE id=?", (cand_id,))

    conn.commit()
    conn.close()

    return jsonify({'message': 'Candidate selected and request marked as fulfilled!'})


# ─── Selections history ───────────────────────────────────────
@app.route('/api/selections', methods=['GET'])
def get_selections():
    """Get all past selections with candidate and request names."""
    conn = get_db()
    rows = conn.execute('''
        SELECT s.id, s.selected_at,
               r.project_name, r.required_role,
               c.name as candidate_name, c.skills
        FROM selections s
        JOIN resource_requests r ON s.request_id = r.id
        JOIN candidates c ON s.candidate_id = c.id
        ORDER BY s.selected_at DESC
    ''').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


# ─── Seed sample data ─────────────────────────────────────────
@app.route('/api/seed', methods=['POST'])
def seed_data():
    """Insert sample data for testing."""
    conn = get_db()
    cursor = conn.cursor()

    # Sample candidates
    sample_candidates = [
        ('Alice Johnson', 'Python, Django, REST API, PostgreSQL, Docker', 5),
        ('Bob Smith', 'React, JavaScript, Node.js, CSS, HTML', 4),
        ('Carol White', 'Python, Machine Learning, TensorFlow, Pandas, SQL', 7),
        ('David Lee', 'Java, Spring Boot, Microservices, Kafka, Docker', 6),
        ('Eva Martinez', 'React, TypeScript, Redux, GraphQL, Jest', 3),
        ('Frank Chen', 'AWS, Terraform, CI/CD, Docker, Kubernetes', 8),
        ('Grace Kim', 'Python, Flask, MySQL, REST API, Git', 2),
        ('Harry Wilson', 'Angular, TypeScript, Node.js, MongoDB, Express', 5),
    ]

    for name, skills, exp in sample_candidates:
        cursor.execute('INSERT INTO candidates (name, skills, experience) VALUES (?, ?, ?)',
                       (name, skills, exp))

    conn.commit()
    conn.close()
    return jsonify({'message': f'Seeded {len(sample_candidates)} sample candidates!'})


# ─── Run ──────────────────────────────────────────────────────
if __name__ == '__main__':
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    init_db()
    print("🚀 TalentMatch Pro Backend running at http://localhost:5000")
    app.run(debug=True, port=5000)