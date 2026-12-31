Campus Lost and Found 🎓

Project Overview

Campus Lost and Found is a web-based platform designed to help college students report lost items and find belongings that have been misplaced on campus.

The system provides a centralized platform where students can share information about lost and found items, making the recovery process easier and more organized.

Problem Statement

Students often lose personal belongings on campus, and finding them can be difficult due to the lack of a centralized reporting system. This project aims to simplify the process through a digital platform.

Key Features

- Web-based campus lost and found platform.
- User-friendly interface.
- Admin login and dashboard.
- Notifications page.
- Smart matching interface for lost and found items.
- Centralized item management.

Technologies Used

- Python
- Flask
- HTML
- CSS
- SQLite
- Pytest
- Git and GitHub
- GitHub Actions (CI)

Project Structure

Campus-Lost-and-Found/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── static/
│   ├── campus.jpg
│   └── style.css
│
├── templates/
│   ├── index.html
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   ├── notifications.html
│   └── smart_matches.html
│
├── tests/
│   └── test_app.py
│
├── uploads/
├── app.py
├── .gitignore
└── README.md

Installation and Setup

1. Clone the repository:

git clone https://github.com/Raikrithika/Campus-Lost-and-Found.git

2. Navigate to the project directory:

cd Campus-Lost-and-Found

3. Create a virtual environment:

python -m venv .venv

4. Activate the virtual environment:

.venv\Scripts\activate

5. Install the required dependencies:

pip install flask pytest pillow werkzeug

6. Run the application:

python app.py

7. Open your browser and visit:

http://127.0.0.1:5000/

Running Automated Tests

Run the following command in the terminal:

pytest -v

The test cases verify the homepage loading and the presence of the Campus Lost and Found content.

Continuous Integration (CI)

GitHub Actions is configured to automatically install dependencies and execute automated tests whenever code changes are pushed to the repository.

This helps verify that the application continues to work correctly after code updates.

Future Improvements

- Student registration and authentication.
- Image-based item identification.
- Improved matching between lost and found reports.
- Email or real-time notifications.
- Enhanced search and filtering.

Author

Krithika P Rai

Campus Lost and Found — A college-focused innovation project.
Admin Login Credentials

Use the following demo credentials to access the admin dashboard:

- Username: admin
- Password: CampusAdmin@2027!

Admin Functionalities

- View submitted claims.
- Approve or reject claims.
- Update item recovery status.