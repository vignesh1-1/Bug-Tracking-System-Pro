Ah, my apologies! The formatting for the code block broke in the previous message because of the nested code snippets inside the README.

Here is the entire `README.md` content safely enclosed in a single code block so you can copy it with one click:

```markdown
# BITS RADAR - Bug Tracking System

## 🎯 Project Objective
BITS RADAR is a robust, full-stack Bug Tracking and Issue Management System designed to log, track, and resolve software bugs efficiently. It streamlines the software development lifecycle by providing a centralized platform for cross-functional teams to manage technical tickets.

## 👥 User Roles & Access Control
The system implements Role-Based Access Control (RBAC) with tailored UI and permissions:
* **Admin / Project Manager:** Full CRUD access, project creation, bulk ticket deletion, and system-wide overrides.
* **Developer:** Can view assigned tickets, post updates/comments, and submit tickets for resolution approval.
* **QA Tester:** Can report new bugs, test developer fixes, and officially mark tickets as "Resolved" or "Closed".
* **Guest (Viewer):** Read-only access to the database and statistics board.

## 🛠️ Technology Stack
* **Backend:** Python, Flask (RESTful API)
* **Database:** MySQL (via XAMPP) & `mysql-connector-python`
* **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
* **Data Visualization:** Chart.js
* **Rich Text Editing:** Quill.js

## ✨ Key Features & Workflows
* **Automated Database Initialization:** The system automatically creates the `bug_tracker_db` database and all required tables (`projects`, `bugs`, `logs`) on the first run.
* **CRUD Operations:** Complete Create, Read, Update, and Delete capabilities for bug tickets and projects.
* **Advanced Filtering & Search:** Real-time search and sorting based on project, priority, status, and assignee.
* **Bulk Operations:** Select multiple tickets for mass resolution, closure, or deletion.
* **Audit Trail & Notifications:** Real-time logging of all ticket updates and a dedicated notification center.
* **Export Engine:** Client-side generation of analytics and database tables into PDF, CSV, and JSON formats.

## 🚀 Local Setup & Installation

1. **Start Local Server:** Open XAMPP Control Panel and start **Apache** and **MySQL**.
2. **Setup Virtual Environment:**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Application:**
   ```bash
   python app.py
   ```
5. **Access the Portal:** Open a web browser and navigate to `http://127.0.0.1:5000`.

```

---

### 🌐 GitHub Version Control (Final Project Requirement)

To check off that final requirement, you need to push this code to GitHub. Create a new, empty repository on your GitHub account, then run these commands in your VS Code terminal (make sure your server is stopped first by pressing `Ctrl + C` in the terminal):

```bash
# 1. Initialize the local Git repository
git init

# 2. Add all your project files
git add .

# 3. Commit the files with a message
git commit -m "Initial commit: Completed Bug Tracking System"

# 4. Rename the default branch to 'main'
git branch -M main

# 5. Link your local folder to your GitHub repository 
# (REPLACE THE URL BELOW WITH YOUR ACTUAL GITHUB REPO URL)
git remote add origin https://github.com/YourUsername/Your-Repo-Name.git

# 6. Push the code to GitHub
git push -u origin main

```