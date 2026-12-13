# EventHub – Event Ticket Booking System

EventHub is a full-stack web application that allows users to discover upcoming events, book tickets, and manage their bookings. Administrators can create, update, delete, and manage events through an admin interface.

## Features

### User Features

- User registration and login.
- JWT-based authentication.
- View upcoming events.
- Search events by name, venue, and category.
- Filter events by date and price range.
- Book multiple tickets.
- View personal bookings.
- Cancel bookings before the event starts.

### Admin Features

- Create new events.
- Update existing events.
- Delete events.
- Add seats to existing events.
- Manage events through Django Admin.

### Business Rules

- Every event has a unique event code.
- Ticket quantity must be at least one.
- Users cannot book more tickets than the available seats.
- Users cannot book past events.
- Users can cancel only their own bookings.
- Cancelled bookings cannot be cancelled again.
- Available seats are restored after cancellation.
- Users cannot cancel bookings after the event starts.
- Only administrators can create, update, delete events, and add seats.

## Technologies Used

### Backend

- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite

### Frontend

- React
- JavaScript
- HTML5
- CSS3
- Tailwind CSS
- Axios
- Vite

### Development Tools

- Visual Studio Code
- Git
- GitHub
- Postman

## Project Structure

```text
incubyte-event-ticket-booking/
│
├── backend/
│   ├── config/
│   ├── events/
│   ├── manage.py
│   ├── requirements.txt
│   └── coverage-report.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── screenshots/
│
├── prompts/
│
├── .gitignore
└── README.md
```

## Setup Instructions

### Prerequisites

Install the following before running the project:

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

Open PowerShell and run:

```powershell
git clone https://github.com/Satya-priya2005/incubyte-event-ticket-booking.git
```

Move into the project folder:

```powershell
cd incubyte-event-ticket-booking
```

### 2. Backend Setup

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Move into the backend folder:

```powershell
cd backend
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create a `.env` file inside the backend folder and add your own Django secret key:

```text
DJANGO_SECRET_KEY=your-generated-secret-key
```

Do not upload the `.env` file or secret key to GitHub.

Apply database migrations:

```powershell
python manage.py migrate
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

Start the Django development server:

```powershell
python manage.py runserver
```

**Backend API base URL:**

`http://127.0.0.1:8000/api/`

**Django Admin:**

`http://127.0.0.1:8000/admin/`

### 3. Frontend Setup

Open a second PowerShell terminal in the project root.

Move into the frontend folder:

```powershell
cd frontend
```

Install frontend dependencies:

```powershell
npm install
```

Start the frontend development server:

```powershell
npm run dev
```

Open the local URL displayed by Vite in your browser.

Usually:

`http://localhost:5173/`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login and obtain JWT tokens |
| GET | `/api/events` | List upcoming events |
| POST | `/api/events` | Create an event (admin only) |
| GET | `/api/events/search` | Search and filter events |
| GET | `/api/events/<id>` | Retrieve event details |
| PUT/PATCH | `/api/events/<id>` | Update an event (admin only) |
| DELETE | `/api/events/<id>` | Delete an event (admin only) |
| POST | `/api/events/<id>/add-seats` | Add seats (admin only) |
| POST | `/api/events/<id>/book` | Book tickets |
| GET | `/api/bookings/me` | View personal bookings |
| POST | `/api/bookings/<id>/cancel` | Cancel a booking |

Event creation and management operations are restricted to administrators.

## Running Tests

To run the backend test suite, open a terminal inside the backend folder with the virtual environment activated.

Run:

```powershell
python manage.py test events
```

## Test Results

### Backend Test Results

The latest verified backend test results are:

| Test Metric | Result |
|---|---:|
| Total tests | 26 |
| Tests passed | 26 |
| Tests failed | 0 |
| System checks | No issues |
| Test status | Successful |

All 26 backend tests passed successfully.

### Frontend Production Build

The frontend production build was verified using:

```powershell
npm run build
```

Results:

- TypeScript compilation: Successful
- Vite production build: Successful
- Modules transformed: 76
- Build errors: 0

## Code Coverage Report

Backend test coverage was measured using Python Coverage.

| Coverage Metric | Result |
|---|---:|
| Total tests | 26 |
| Total statements | 463 |
| Statements covered | 442 |
| Statements missed | 21 |
| Overall code coverage | 95% |

To generate the coverage report, run these commands from the backend folder:

```powershell
coverage run manage.py test events
coverage report -m
```

The detailed coverage report is available in:

`backend/coverage-report.txt`

## Screenshots

Application screenshots are available in the `screenshots/` directory.

They demonstrate the application's main pages and functionality, including:

- Event listing
- User registration and login
- My Bookings
- Admin Management
- Event creation and management
- Search and filtering

## My AI Usage

ChatGPT was used as an AI assistance tool during the development of this project.

### How I Used AI

I used ChatGPT to:

- Understand the assessment requirements.
- Learn Django, Django REST Framework, and React concepts.
- Understand API development and JWT authentication.
- Review and correct code.
- Debug backend and frontend integration issues.
- Develop and improve backend test cases.
- Understand test failures and improve code coverage.
- Prepare project documentation.

### My Reflection

AI assistance helped me understand unfamiliar concepts, solve development issues, and improve my problem-solving approach.

I reviewed the suggested code, made changes where necessary, and tested the application locally.

I also manually tested important user and administrator workflows, including registration, login, event creation, ticket booking, cancellation, and seat restoration.

I learned that AI can be a useful development assistant, but understanding the code and verifying the results are equally important.

The AI conversation history related to this assessment is available in the `prompts/` directory.

## Git and Test-Driven Development

The Git repository was initialized after the initial implementation, so the complete original development process is not represented by a historical Red-Green-Refactor commit sequence.

I later demonstrated a genuine TDD cycle by:

1. Writing a test for invalid start-date input.
2. Running the test and confirming that it failed (RED).
3. Updating the implementation to reject invalid dates (GREEN).
4. Running the complete backend test suite and confirming that all 26 tests passed.

Future changes will follow the Red-Green-Refactor approach.

## Repository

**GitHub Repository:**

https://github.com/Satya-priya2005/incubyte-event-ticket-booking

## License

This project was created as part of a technical assessment.