-- ════════════════════════════════════════════
-- TalentMatch Pro — SQLite Schema
-- Run this manually or let app.py auto-create it
-- ════════════════════════════════════════════

-- Table: resource_requests
-- Stores PM's resource requirements
CREATE TABLE IF NOT EXISTS resource_requests (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name     TEXT    NOT NULL,           -- Name of the project
    required_role    TEXT    NOT NULL,           -- e.g. "Full Stack Developer"
    project_duration TEXT    NOT NULL,           -- e.g. "6 months"
    start_date       TEXT    NOT NULL,           -- ISO date string
    num_resources    INTEGER NOT NULL,           -- How many people needed
    keywords         TEXT    NOT NULL,           -- Comma-separated skill keywords
    job_description  TEXT,                       -- Auto-generated JD text
    status           TEXT    DEFAULT 'pending',  -- pending | fulfilled
    created_at       TEXT    DEFAULT CURRENT_TIMESTAMP
);

-- Table: candidates
-- Stores candidate profiles added by RMG team
CREATE TABLE IF NOT EXISTS candidates (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,               -- Full name
    skills      TEXT    NOT NULL,               -- Comma-separated skills
    experience  INTEGER NOT NULL,               -- Years of experience
    status      TEXT    DEFAULT 'available',    -- available | allocated
    created_at  TEXT    DEFAULT CURRENT_TIMESTAMP
);

-- Table: selections
-- Records which candidate was chosen for which request
CREATE TABLE IF NOT EXISTS selections (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id   INTEGER NOT NULL,
    candidate_id INTEGER NOT NULL,
    selected_at  TEXT    DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id)   REFERENCES resource_requests(id),
    FOREIGN KEY (candidate_id) REFERENCES candidates(id)
);

-- ────────────────────────────────────────────
-- Sample Data (for manual testing)
-- ────────────────────────────────────────────

INSERT INTO candidates (name, skills, experience) VALUES
  ('Alice Johnson',  'Python, Django, REST API, PostgreSQL, Docker', 5),
  ('Bob Smith',      'React, JavaScript, Node.js, CSS, HTML', 4),
  ('Carol White',    'Python, Machine Learning, TensorFlow, Pandas, SQL', 7),
  ('David Lee',      'Java, Spring Boot, Microservices, Kafka, Docker', 6),
  ('Eva Martinez',   'React, TypeScript, Redux, GraphQL, Jest', 3),
  ('Frank Chen',     'AWS, Terraform, CI/CD, Docker, Kubernetes', 8),
  ('Grace Kim',      'Python, Flask, MySQL, REST API, Git', 2),
  ('Harry Wilson',   'Angular, TypeScript, Node.js, MongoDB, Express', 5);
