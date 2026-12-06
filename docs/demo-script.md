# 10-minute demo script

Every member speaks. Open all links before the session: live app, GitHub repo (README,
latest CI run, a pull request, tag v1.0), Jira board and burndown/velocity chart.

| Time | Speaker | What to show |
|---|---|---|
| 0:00–1:00 | PO | The problem: rooms, PCs and kits are double-booked. The users. The 4 MVP epics and the 2 key rules. |
| 1:00–3:00 | Dev 1 | **E1**: log in as `student1` → Catalogue (out-of-service kit greyed out) → Availability for Thursday, rooms only. |
| 3:00–5:00 | Dev 2 | **E2 + key rules**: book a room 10:00–11:00 → `student2` tries 10:30–11:30 (refused) → 11:00–12:00 (allowed) → `student1` tries a third hour (2-hour limit). |
| 5:00–6:30 | Dev 3 | **E3**: My bookings → cancel → the cancelled hour no longer counts, booking works again. |
| 6:30–8:00 | Dev 4 | **E4**: log in as `admin` → block a room for a lecture → its booking is cancelled → student sees "Unavailable – Lecture". |
| 8:00–9:00 | CI-CD | Latest CI run (lint, tests, coverage, behave, Docker), branch protection, tag v1.0, how Render deploys and how to roll back. |
| 9:00–10:00 | SM | Jira: Sprint goals, burndown/velocity, DoD, retro action items, what users told us and the stories it produced. |
