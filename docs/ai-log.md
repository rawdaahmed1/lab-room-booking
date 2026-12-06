# AI use log

We used AI tools as an assistant. Every output was read, run and checked by a team member before
it was merged. Each team member adds a row when they use AI for their work.

| Date | Who | Tool | What we asked for | What we used | How we verified it |
|---|---|---|---|---|---|
| | | Claude | Turn the Week 4 user stories into Given-When-Then acceptance criteria and a Jira import file | The scenarios for the top 6 stories | PO checked each scenario against the story; team discussed them in Planning Poker |
| | | Claude | First version of the booking rules (`lrb/booking.py`) and their unit tests | Overlap check, daily limit, the other rules | Ran pytest; checked edge cases by hand: back-to-back bookings, exactly 2 hours, cancelled bookings, a booking that covers another |
| | | Claude | Flask pages, CI workflow, Dockerfile and `render.yaml` | Project structure and config | CI run green on GitHub; deployed to Render and tested every epic on the live URL |
| | | Claude | Gherkin scenarios and step definitions (`features/`) | 9 scenarios | `behave` all green; changed one expected message to see a scenario fail, then changed it back |

## What AI got wrong or we changed

-
