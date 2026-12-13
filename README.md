# TicketNest: Event Ticket Booking System

A full-stack app where admins manage events and users search, book and cancel tickets.

**Stack:** FastAPI, SQLAlchemy, SQLite (file database), JWT auth, pytest | React (Vite), Tailwind CSS

## Features
- Register and log in (JWT token, passwords hashed with bcrypt)
- Admin: add, update and delete events, and add seats
- Users: view upcoming events and search by name, venue, category, date range and price range
- Book tickets (choose a count), view "My Bookings", cancel a booking
- The Book button is disabled when an event is sold out or already started

## Architecture
routes (`app/api`) -> services (`app/services`) -> models (`app/models`)

- **Routes** only parse the request and call a service.
- **Services** hold the business rules, so they can be tested without HTTP.
- **Models** define the database tables.
- **Errors** are mapped to HTTP codes in one place (`app/core/errors.py`) and always use the shape `{"error": {"code": "...", "message": "..."}}`.
- **Clock** is injectable (`app.state.now`) so time-based rules can be tested.

## Business rules implemented
- Event codes are unique (stored uppercase, enforced by a database unique index and in the service)
- Ticket count must be a whole number from 1 up to the seats available; invalid requests are rejected and seats stay unchanged
- Past events cannot be booked
- Each booking stores user, event, tickets, total price (price at booking time x tickets), booking time and status
- Only the owner can cancel, only before the event starts, and never twice; cancelling returns the seats in the same transaction
- Seats are reduced with one conditional `UPDATE ... WHERE seats_available >= n`, so the database refuses to oversell
- Admins are created by a seed script, never through the API

## Run the backend
    cd backend
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    $env:ADMIN_EMAIL="admin@example.com"; $env:ADMIN_PASSWORD="Admin12345!"
    python -m app.seed_admin
    uvicorn app.main:app --reload

API docs: http://localhost:8000/docs

## Run the frontend
    cd frontend
    npm install
    npm run dev

Open http://localhost:5173 and log in with the admin you seeded, or register a normal user.

## Run the tests
    cd backend
    python -m pytest --cov=app --cov-report=term-missing

## Test report
46 backend tests pass (auth, events, search, bookings, cancellation). Each test uses its own fresh SQLite file.

  
The frontend was tested manually (register, login, add event, search, book, sold out, cancel), not with automated tests.

## Screenshots
![Login](docs/login.png)
![Events](docs/events.png)
![Book dialog](docs/book.png)
![My Bookings](docs/bookings.png)
![Admin form](docs/admin.png)

## My AI Usage
**Tools:** Claude (planning, code and test generation, explanations, debugging help) and one other AI assistant (initial repo and folder setup commands). All chats are in `prompts/`.

**How I used them:** I used AI to plan the build order, generate most of the backend, tests and frontend, and to explain commands and errors I did not understand. I ran every command, ran the test suite, and checked the app by hand in the browser.

**Honest note on process:** I had a tight time limit and I am new to Python and FastAPI (my main language is Java). Most of the code was generated in bulk and pasted in, so the commit history is **not a strict red-green-refactor trail**. I did not fake dates or rewrite history. After the app worked, I started reading the code to understand it, especially the booking logic in `booking_service.py`.

**Where things went wrong and I fixed them:**
- A typo (`bod` instead of `body`) in my first test gave a wrong-reason failure
- Several files were saved empty and committed, so pytest could not find the fixtures
- `vite.config.js` had two `export default` lines because I pasted below the old code
- Vite scaffolded the wrong template the first time, so I recreated it as React
- I ran npm commands from the wrong folder
- I started with Node/Prisma, then switched to FastAPI after another assistant suggested Python

**Reflection:** AI made setup and boilerplate much faster, but I learned that generated code is only useful if I can run it, read it and explain it. I am continuing to study the code and plan to add my own tests.

## What I would improve
- A real threaded concurrency test for overbooking
- Automated frontend tests
- Pagination on the events list
- Deployment and a CI pipeline
- Refresh tokens and rate limiting on login