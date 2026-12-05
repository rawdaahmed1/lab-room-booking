# Lab & Room Booking System

Students, teaching assistants and the lab admin book project rooms, lab PCs and hardware kits
without double-booking.

| | |
|---|---|
| **Live app** | `https://<your-app>.onrender.com` |
| **Jira board** | `https://<your-site>.atlassian.net/jira/software/projects/<KEY>/boards/<id>` |
| **Course** | SET 312 Agile Software Engineering · ECU · Dr Cherry Aly |
| **Release** | `v1.0` |

## Team

| Student ID | Name | Role Sprints 1–2 | Role Sprints 3–4 | Delivered |
|---|---|---|---|---|
| | Youssef | | | Booking rules (LRB-4, LRB-5), login (LRB-7), CI/CD |
| | Rawda | | | E1 Find a Resource (LRB-1, LRB-2) |
| | Peter | | | E2 Book a Slot + E3 My Bookings (LRB-3, LRB-8, LRB-9) |
| | Abdelrahmen | | | E4 Admin Control (LRB-6, LRB-10, LRB-11), docs |

PO and SM were rotated at the start of Sprint 3.

## MVP epics

| Epic | What a user can do | Stories |
|---|---|---|
| E1 Find a Resource | Browse the catalogue (rooms, lab PCs, kits) and see free/busy hours for a day | LRB-1, LRB-2 |
| E2 Book a Slot | Book a free slot; the key rules are enforced | LRB-3, LRB-4, LRB-5 |
| E3 Account & My Bookings | Log in, see my bookings, cancel a booking | LRB-7, LRB-8, LRB-9 |
| E4 Admin Control | Add resources, mark them out of service, block slots for lectures/maintenance | LRB-6, LRB-10, LRB-11 |

### Key rules

1. **No overlapping bookings (LRB-4).** A resource cannot be booked twice at the same time.
   Back-to-back bookings (10:00–11:00, then 11:00–12:00) are allowed.
2. **2 hours per student per day (LRB-5).** Cancelled bookings do not count.
   Teaching assistants and the admin have no daily limit.

Other rules: opening hours 08:00–20:00, no bookings in the past, out-of-service resources and
blocked slots cannot be booked. When the admin blocks a slot, bookings in it are cancelled.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Student | `student1` | `student123` |
| Student | `student2` | `student123` |
| Teaching assistant | `ta1` | `ta123` |
| Lab admin | `admin` | `admin123` |

## Architecture

```
lrb/booking.py              pure booking rules (no Flask, no database), written test-first
lrb/db.py, lrb/repository.py  SQLite schema, demo data and all SQL
lrb/services/               use cases, one file per epic: availability, bookings, admin
lrb/views/                  Flask pages, one blueprint per epic: auth, find, bookings, admin
lrb/templates/              HTML pages
tests/                      pytest, one file per epic + rules + repository
features/                   Gherkin scenarios (behave): login, booking rules, admin
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
flask --app lrb run --debug          # http://127.0.0.1:5000
```

## Quality checks (the same as CI)

```bash
ruff check .
python -m pytest --cov=lrb --cov-report=term-missing --cov-fail-under=80
python -m behave
```

## CI/CD

- **CI** (`.github/workflows/ci.yml`) runs on every pull request and every push to `main`:
  Ruff → pytest with coverage ≥ 80% → behave → Docker build and a `/health` smoke test.
- **Branch protection** on `main`: pull request with 1 approving review, CI must pass.
- **CD**: Render builds the `Dockerfile` and deploys every push to `main` (`render.yaml`).
  Details and rollback: [docs/deployment.md](docs/deployment.md).

## Agile documents

- [Definition of Done](docs/definition-of-done.md)
- [Sprint 4 retrospective](docs/sprint4-retro.md)
- [User feedback record](docs/user-feedback.md)
- [AI use log](docs/ai-log.md)
- [Demo script](docs/demo-script.md)
