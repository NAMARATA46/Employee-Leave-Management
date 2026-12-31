# Employee Leave Management System

A web-based Employee Leave Management System built using Python, Flask and SQLite.

This project allows employees to submit leave applications and view their leave application history.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Git and GitHub

## Current Features

- Employee dashboard
- Apply for leave
- Submit leave applications
- Store applications in SQLite database
- View leave application history
- Display application status (Pending)

## Project Structure

```text
Employee-Leave-Management/
│
├── app.py
├── database.py
├── database.db
├── requirements.txt
├── .gitignore
│
├── static/
│   └── style.css
│
├── templates/
│   ├── index.html
│   ├── dashboard.html
│   ├── apply_leave.html
│   └── leave_history.html
│
└── tests/
    └── test_app.py
```

The local database and Python virtual environment are excluded from Git using `.gitignore`.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/NAMARATA46/Employee-Leave-Management.git
```

### 2. Navigate to the project

```bash
cd Employee-Leave-Management
```

### 3. Create a virtual environment

```bash
python3 -m venv venv
```

### 4. Activate the virtual environment

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

http://127.0.0.1:5000

## Future Enhancements

- HR dashboard
- Approve and reject leave requests
- Employee authentication
- HR authentication and role-based access
- Leave balance calculation
- Form validation
- Automated testing using Pytest
- Docker containerization
- Jenkins CI/CD pipeline
- Deployment monitoring and rollback

## Project Status

Under development.

This project is being developed as a hands-on learning project to practice Python, Flask, database management and DevOps concepts.

## Author

NAMARATA46

GitHub: https://github.com/NAMARATA46

Testing automatic Jenkins webhook trigger.
