CampusConnect – Campus Lost & Found 🎓

🌐 Live Demo

Live Website: https://campus-lost-and-found-26jc.onrender.com

GitHub Repository: https://github.com/Raikrithika/Campus-Lost-and-Found

📌 Project Overview

CampusConnect is a web-based Campus Lost and Found platform designed to help students report lost belongings, discover found items, and reconnect with their missing possessions.

The platform provides a centralized system for reporting, searching, claiming, and managing lost and found items within a college campus.

🎯 Problem Statement

Students often lose personal belongings on campus, and recovering them can be difficult due to the absence of a centralized reporting system. CampusConnect provides a digital solution to make the process easier, faster, and more organized.

✨ Key Features

- Report lost and found items.
- Browse all reported items.
- Search and filter items.
- Upload item images.
- Submit claims for found items.
- Admin login and dashboard.
- Admin claim management.
- Notifications page.
- Smart matching of lost and found items.
- Update item recovery status.

🛠️ Technologies Used

- Python
- Flask
- HTML5
- CSS3
- JavaScript
- SQLite
- Git and GitHub
- Pytest
- GitHub Actions
- Render (Deployment)

📂 Project Structure

Campus-Lost-and-Found/
│
├── .github/
│   └── workflows/
├── static/
│   ├── campus.jpg
│   └── style.css
├── templates/
│   ├── index.html
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   ├── notifications.html
│   └── smart_matches.html
├── tests/
│   └── test_app.py
├── uploads/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md

⚙️ Installation and Setup

1. Clone the repository:

git clone https://github.com/Raikrithika/Campus-Lost-and-Found.git

2. Navigate to the project directory:

cd Campus-Lost-and-Found

3. Create a virtual environment:

python -m venv .venv

4. Activate the environment (Windows):

.venv\Scripts\activate

5. Install dependencies:

pip install -r requirements.txt

6. Run the application:

python app.py

7. Open the browser:

http://127.0.0.1:5000/

🔐 Admin Configuration

Admin credentials are securely configured using environment variables.

The following environment variables are used:

- "SECRET_KEY" – Flask application secret key.
- "ADMIN_USERNAME" – Admin username.
- "ADMIN_PASSWORD_HASH" – Hashed admin password.

Admin credentials are configured through Render environment variables and are not stored in this public repository.

🧪 Running Automated Tests

Execute the following command:

pytest -v

🚀 Deployment

The application is deployed using Render.

Live URL:
https://campus-lost-and-found-26jc.onrender.com

GitHub is connected to Render for deployment from the main branch.

🔮 Future Enhancements

- Student registration and authentication.
- Email notifications.
- Improved item-matching functionality.
- Enhanced search and filtering.
- Persistent cloud database and image storage.

👩‍💻 Author

Krithika P Rai

CampusConnect – Connecting Students with Their Lost Belongings.
Continuous Integration with GitHub Actions

CampusConnect uses GitHub Actions to automate testing.

- Tests run automatically whenever code is pushed to the main branch.
- Pytest executes the automated test cases.
- The workflow checks the application's main functionality.
- GitHub Actions displays the test results as successful or failed.

Workflow file: ".github/workflows/tests.yml"

This helps maintain code quality and identify errors whenever changes are made to the project.