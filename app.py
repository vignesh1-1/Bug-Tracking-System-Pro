from flask import Flask, render_template, jsonify, request
import mysql.connector
from mysql.connector import Error
import os
import random
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# --- DATABASE CONFIGURATION ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',      # Default XAMPP username
    'password': '',      # Default XAMPP password is empty
    'database': 'bug_tracker_db'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    try:
        # Connect without specific database to create it if it doesn't exist
        conn = mysql.connector.connect(host=DB_CONFIG['host'], user=DB_CONFIG['user'], password=DB_CONFIG['password'])
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.close()

        # Connect to the specified database to set up tables
        conn = get_db_connection()
        cursor = conn.cursor()

        # Create Projects Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                name VARCHAR(255) PRIMARY KEY,
                start_range INT,
                end_range INT,
                deleted_count INT DEFAULT 0
            )
        ''')

        # Create Bugs Table (Using TEXT for JSON arrays to ensure wide compatibility)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bugs (
                bug_id VARCHAR(50) PRIMARY KEY,
                project VARCHAR(255),
                tag VARCHAR(100),
                description TEXT,
                related_bug VARCHAR(50),
                attachments TEXT,
                status VARCHAR(50),
                priority VARCHAR(50),
                assignee VARCHAR(100),
                due_date VARCHAR(50),
                comments TEXT,
                history TEXT,
                created_at VARCHAR(100)
            )
        ''')

        # Create Logs Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                action VARCHAR(100),
                bug_id VARCHAR(50),
                description TEXT,
                timestamp VARCHAR(100)
            )
        ''')
        conn.commit()

        # Seed default projects if none exist
        cursor.execute("SELECT COUNT(*) as count FROM projects")
        if cursor.fetchone()[0] == 0:
            default_projects = [
                ("E-Commerce Website", 1000, 1999, 0),
                ("Mobile App", 2000, 2999, 0),
                ("Government Portal", 3000, 3999, 0),
                ("General", 4000, 4999, 0)
            ]
            cursor.executemany(
                "INSERT INTO projects (name, start_range, end_range, deleted_count) VALUES (%s, %s, %s, %s)",
                default_projects
            )
            conn.commit()

    except Error as e:
        print(f"Database Initialization Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# Run DB initialization on startup
init_db()

def log_activity(action, bug_id, description):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        timestamp = datetime.utcnow().isoformat()
        cursor.execute(
            "INSERT INTO logs (action, bug_id, description, timestamp) VALUES (%s, %s, %s, %s)",
            (action, bug_id, description, timestamp)
        )
        conn.commit()
    except Error as e:
        print(f"Log Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

# --- PROJECT ENDPOINTS ---
@app.route('/api/projects', methods=['GET'])
def get_projects():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT name, start_range, end_range, deleted_count FROM projects")
    projects = cursor.fetchall()
    conn.close()
    return jsonify(projects)

@app.route('/api/projects', methods=['POST'])
def create_project():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO projects (name, start_range, end_range, deleted_count) VALUES (%s, %s, %s, %s)",
            (data.get("name"), int(data.get("start_range")), int(data.get("end_range")), 0)
        )
        conn.commit()
        return jsonify({"message": "Project created successfully"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()

# --- BUG ENDPOINTS ---
@app.route('/api/bugs', methods=['GET'])
def get_bugs():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM bugs")
    bugs = cursor.fetchall()
    conn.close()
    
    # Deserialize JSON strings back to Python lists/dicts for the frontend
    for bug in bugs:
        bug['attachments'] = json.loads(bug['attachments']) if bug['attachments'] else []
        bug['comments'] = json.loads(bug['comments']) if bug['comments'] else []
        bug['history'] = json.loads(bug['history']) if bug['history'] else []
        
    return jsonify(bugs)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT action, bug_id, description, timestamp FROM logs ORDER BY timestamp DESC LIMIT 100")
    logs = cursor.fetchall()
    conn.close()
    return jsonify(logs)

@app.route('/api/bugs', methods=['POST'])
def create_bug():
    data = request.json
    project_name = data.get('project', 'General')
    timestamp = datetime.utcnow().isoformat()
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT start_range, end_range FROM projects WHERE name = %s", (project_name,))
    proj_doc = cursor.fetchone()
    
    if proj_doc:
        bug_id = f"BUG-{random.randint(proj_doc['start_range'], proj_doc['end_range'])}"
    else:
        bug_id = f"BUG-{random.randint(9000, 9999)}"

    comments = []
    initial_comment = data.get('comment', '').strip()
    if initial_comment and initial_comment not in ['<p><br></p>', '<p></p>']:
        comments.append({
            "author": data.get('author', 'System'),
            "role": data.get('role', 'Team Member'),
            "text": initial_comment,
            "timestamp": timestamp
        })

    history = [{"action": "Ticket Created", "author": data.get('author', 'System'), "timestamp": timestamp}]

    try:
        cursor.execute('''
            INSERT INTO bugs (bug_id, project, tag, description, related_bug, attachments, 
                            status, priority, assignee, due_date, comments, history, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            bug_id, project_name, data.get('tag', 'Frontend'), data.get('description'),
            data.get('related_bug', ''), json.dumps(data.get('attachments', [])),
            data.get('status', 'Open'), data.get('priority', 'Medium'),
            data.get('assignee', 'Unassigned'), data.get('due_date', ''),
            json.dumps(comments), json.dumps(history), timestamp
        ))
        conn.commit()
        log_activity("CREATED", bug_id, f"Reported new ticket in {project_name}")
        return jsonify({"message": "Bug created successfully", "bug": {"bug_id": bug_id}}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@app.route('/api/bugs/<bug_id>', methods=['PUT'])
def update_bug(bug_id):
    data = request.json
    timestamp = datetime.utcnow().isoformat()
    author = data.get('author', 'System')
    new_status = data.get('status')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Fetch current history to append to it
    cursor.execute("SELECT history FROM bugs WHERE bug_id = %s", (bug_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Bug not found"}), 404
        
    history = json.loads(row['history']) if row['history'] else []
    history.append({"action": f"Updated Status to '{new_status}' or modified details.", "author": author, "timestamp": timestamp})

    cursor.execute('''
        UPDATE bugs SET 
            project = %s, tag = %s, description = %s, status = %s, 
            priority = %s, assignee = %s, due_date = %s, history = %s
        WHERE bug_id = %s
    ''', (
        data.get('project'), data.get('tag'), data.get('description'), new_status,
        data.get('priority'), data.get('assignee'), data.get('due_date'), 
        json.dumps(history), bug_id
    ))
    conn.commit()
    
    if cursor.rowcount > 0:
        log_activity("UPDATED", bug_id, f"Updated details/status to '{new_status}'")
        conn.close()
        return jsonify({"message": "Bug updated successfully"}), 200
        
    conn.close()
    return jsonify({"error": "Bug not found"}), 404

@app.route('/api/bugs/bulk/status', methods=['PUT'])
def bulk_update_status():
    data = request.json
    bug_ids = data.get('bug_ids', [])
    new_status = data.get('status', 'Resolved')
    author = data.get('author', 'System')
    timestamp = datetime.utcnow().isoformat()
    
    if not bug_ids:
        return jsonify({"error": "No bug IDs provided"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    updated_count = 0
    for b_id in bug_ids:
        cursor.execute("SELECT history FROM bugs WHERE bug_id = %s", (b_id,))
        row = cursor.fetchone()
        if row:
            history = json.loads(row['history']) if row['history'] else []
            history.append({"action": f"Bulk {new_status}", "author": author, "timestamp": timestamp})
            cursor.execute("UPDATE bugs SET status = %s, history = %s WHERE bug_id = %s", (new_status, json.dumps(history), b_id))
            updated_count += cursor.rowcount

    conn.commit()
    conn.close()

    if updated_count > 0:
        log_activity("BULK UPDATE", "MULTIPLE", f"{author} bulk changed {updated_count} tickets to {new_status}.")
        return jsonify({"message": f"{updated_count} bugs updated successfully"}), 200
    return jsonify({"error": "No bugs updated"}), 404

@app.route('/api/bugs/bulk/delete', methods=['POST'])
def bulk_delete_bugs():
    data = request.json
    bug_ids = data.get('bug_ids', [])
    author = data.get('author', 'System')
    
    if not bug_ids:
        return jsonify({"error": "No bug IDs provided"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    format_strings = ','.join(['%s'] * len(bug_ids))
    
    # Increment deleted counts for corresponding projects
    cursor.execute(f"SELECT project FROM bugs WHERE bug_id IN ({format_strings})", tuple(bug_ids))
    for row in cursor.fetchall():
        proj_name = row['project']
        cursor.execute("UPDATE projects SET deleted_count = deleted_count + 1 WHERE name = %s", (proj_name,))
        
    cursor.execute(f"DELETE FROM bugs WHERE bug_id IN ({format_strings})", tuple(bug_ids))
    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()

    if deleted_count > 0:
        log_activity("BULK DELETE", "MULTIPLE", f"{author} bulk deleted {deleted_count} tickets.")
        return jsonify({"message": f"{deleted_count} bugs deleted successfully"}), 200
    return jsonify({"error": "No bugs deleted"}), 404

@app.route('/api/bugs/<bug_id>', methods=['DELETE'])
def delete_bug(bug_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT project FROM bugs WHERE bug_id = %s", (bug_id,))
    row = cursor.fetchone()
    if row:
        project_name = row['project']
        cursor.execute("UPDATE projects SET deleted_count = deleted_count + 1 WHERE name = %s", (project_name,))
        
    cursor.execute("DELETE FROM bugs WHERE bug_id = %s", (bug_id,))
    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()

    if deleted_count > 0:
        log_activity("DELETED", bug_id, "Removed ticket from database")
        return jsonify({"message": "Bug deleted successfully"}), 200
    return jsonify({"error": "Bug not found"}), 404

@app.route('/api/bugs/<bug_id>/comments', methods=['POST'])
def add_comment(bug_id):
    data = request.json
    comment = {
        "author": data.get("author", "User"),
        "role": data.get("role", "Team Member"),
        "text": data.get("text", ""),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT comments FROM bugs WHERE bug_id = %s", (bug_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Bug not found"}), 404
        
    comments = json.loads(row['comments']) if row['comments'] else []
    comments.append(comment)
    
    cursor.execute("UPDATE bugs SET comments = %s WHERE bug_id = %s", (json.dumps(comments), bug_id))
    conn.commit()
    conn.close()
    
    return jsonify({"message": "Comment added", "comment": comment}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)