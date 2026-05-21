# Task Manager Web Application

A full-featured Task Management Web Application built using **Flask** and organized using the **MVC architecture**.  
The application allows users to manage tasks, organize them into groups/categories, and handle authentication with a clean and scalable backend structure.

---

# Features

- User Authentication System
  - Register
  - Login
  - Logout

- Task Management
  - Create Tasks
  - Update Tasks
  - Delete Tasks
  - Mark Tasks as Completed

- Groups / Categories Management

- Flask Blueprints Architecture

- SQLAlchemy Database Integration

- MVC Project Structure

- Docker Support

- Ready for Deployment

---

# Tech Stack

## Backend
- Python
- Flask
- Flask SQLAlchemy
- Flask Login
- SQLite

## Frontend
- HTML5
- CSS3
- Jinja2 Templates

## DevOps & Deployment
- Docker
- Docker Compose
- Render

---

# Project Structure

```bash
task-manager/
│
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── groups.py
│   │   └── tasks.py
│   │
│   ├── templates/
│   │   ├── categories.html
│   │   ├── dashboard.html
│   │   ├── group_detail.html
│   │   ├── groups.html
│   │   ├── layout.html
│   │   ├── login.html
│   │   └── register.html
│   │
│   ├── __init__.py
│   └── models.py
│
├── instance/
├── venv/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

---

# Installation & Setup

## 1. Clone Repository

```bash
git clone https://github.com/MaiEbrahim2005/task-manager.git
cd task-manager
```

---

## 2. Create Virtual Environment

```bash
python -m venv venv
```

---

## 3. Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

---

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Run Application

```bash
python run.py
```

---

# Docker Setup

## Build Docker Container

```bash
docker-compose build
```

## Run Docker Container

```bash
docker-compose up
```

---

# Application Screens

- Login Page
- Register Page
- Dashboard
- Task Management
- Groups Management

---

# Future Improvements

- REST API Integration
- JWT Authentication
- Email Notifications
- Due Dates & Reminders
- Task Priority Levels
- Dark Mode
- Drag & Drop Tasks
- PostgreSQL Support

---

# Author

## Mai Ebrahim

- GitHub: https://github.com/MaiEbrahim2005

---

# License

This project is created for educational and portfolio purposes.