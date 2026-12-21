# Smart Library Management System

A team-built web application for managing library books, members, loans, returns, overdue records, and fines. The project demonstrates a complete DevOps workflow using Git, GitHub, Jenkins, SonarQube, and Docker.

## Team

| Member | USN | GitHub | Contribution |
|---|---|---|---|
| Nagendra A.S. | 4VV24CI113 | Nagendraas612 | App shell, dashboard, Jenkins pipeline |
| M.V Gowri Urs | 4VV24CI090 | gowriursmv-lab | Books module, Docker setup |
| Inchara C.S. | 4VV24CI065 | inchara-code | Members module, SonarQube configuration |
| Lakshya S | 4VV24CI081 | lakshyas1609-hash | Loans, returns, overdue, fines, documentation |

## Features

- Dashboard with library counts and a health endpoint
- Add, list, and search books
- Duplicate ISBN validation
- Register, list, and search members
- Duplicate member-email validation
- Issue books for 14 days
- Maximum of 3 active loans per member
- Duplicate active-loan prevention
- Return books and restore available copies
- Active, overdue, and returned loan status
- Fine calculation of Rs. 5 per overdue day, capped at Rs. 500

## Technology Stack

- Python 3.12
- Flask
- HTML and CSS
- SQLite
- Python `unittest`
- Git and GitHub
- Jenkins
- SonarQube
- Docker

## Run Locally

```powershell
git clone https://github.com/Nagendraas612/smart-library-management-system.git
cd smart-library-management-system
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open `http://localhost:5000`.

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected result: 12 tests pass.

## Run with Docker

```powershell
docker build -t smart-library-management-system .
docker run --rm -p 5000:5000 smart-library-management-system
```

Open `http://localhost:5000`. The health endpoint is available at `http://localhost:5000/health`.

## Jenkins Pipeline

The Jenkins pipeline performs these stages:

1. Checkout the GitHub repository
2. Create a Python virtual environment
3. Install dependencies
4. Run unit tests and generate coverage
5. Run SonarQube analysis
6. Wait for the SonarQube Quality Gate
7. Build the Docker image
8. Start the container and verify the `/health` endpoint

## GitHub Collaboration

Each module was developed on a separate branch and merged through a pull request after review by another team member. This keeps every member's contribution visible in the repository history.

## Demo Flow

1. Open the dashboard.
2. Add a book from the Books page.
3. Register a member from the Members page.
4. Issue the book from the Loans page.
5. Show the active loan and reduced available-copy count.
6. Return the book and show the restored copy count.
7. Show the GitHub pull requests and contributors.
8. Run the Jenkins pipeline and show the SonarQube Quality Gate and Docker smoke test.
