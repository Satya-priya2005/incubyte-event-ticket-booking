# EventHub – Event Ticket Booking System

EventHub is a full-stack web application that allows users to discover events, book tickets, and manage their bookings. Administrators can create and manage events.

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
- Create, update, and delete events.
- Add seats to existing events.
- Manage events through Django admin.

### Business Rules
- Every event has a unique event code.
- Ticket quantity must be at least one.
- Users cannot book more tickets than available.
- Users cannot book past events.
- Users can cancel only their own bookings.
- Cancelled bookings cannot be cancelled again.
- Seats are restored after cancellation.
- Users cannot cancel after the event starts.

## Technologies Used

**Backend**
- Python
- Django
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite

**Frontend**
- React
- JavaScript
- HTML5
- CSS3
- Tailwind CSS
- Axios
- Vite

## Project Structure

```text
incubyte-event-ticket-booking/
├── backend/
│   ├── config/
│   ├── events/
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
├── .gitignore
└── README.md
```

## Setup Instructions

### Backend Setup

1. Open PowerShell in the project root.
2. Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

3. Move to the backend folder:

```powershell
cd backend
```

4. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

5. Create a `.env` file containing your own secret key:

```text
DJANGO_SECRET_KEY=your-generated-secret-key
```

Do not upload the `.env` file to GitHub.

6. Apply database migrations:

```powershell
python manage.py migrate
```

7. Create an administrator account:

```powershell
python manage.py createsuperuser
```

8. Start the backend:

```powershell
python manage.py runserver
```

Backend URL: http://127.0.0.1:8000/

### Frontend Setup

Open a second terminal and run:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Login and obtain JWT tokens |
| GET | `/api/events` | List upcoming events |
| GET | `/api/events/search` | Search and filter events |
| GET | `/api/events/<id>` | Retrieve event details |
| PUT/PATCH | `/api/events/<id>` | Update an event |
| DELETE | `/api/events/<id>` | Delete an event |
| POST | `/api/events/<id>/add-seats` | Add seats |
| POST | `/api/events/<id>/book` | Book tickets |
| GET | `/api/bookings/me` | View personal bookings |
| POST | `/api/bookings/<id>/cancel` | Cancel a booking |

Event creation and management are restricted to administrators.

## Running Tests

From the backend folder:

```powershell
python manage.py test events
```

### Test Results

Latest verified backend test result:

- Total tests: 25
- Passed: 25
- Failed: 0

## Screenshots

Application screenshots will be added to the `screenshots/` directory.

## My AI Usage

ChatGPT was used as an AI assistance tool during development.

It helped me:
- Understand the assessment requirements.
- Learn Django and React concepts.
- Review and correct code.
- Debug backend and frontend integration issues.
- Improve test coverage.
- Prepare project documentation.

I reviewed and tested the code locally. The backend test suite passed all 25 tests, and the frontend production build completed successfully.

**Reflection:** AI assistance helped me understand unfamiliar concepts and resolve development issues. I also manually tested important user and administrator workflows.

## Git and Test-Driven Development

The Git repository was initialized after the main implementation. Therefore, the original development process is not represented by a complete historical Red-Green-Refactor commit sequence.

The current backend test suite passes all 25 tests.

## License

This project was created as part of a technical assessment.