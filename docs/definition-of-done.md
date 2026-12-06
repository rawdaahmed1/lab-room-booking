# Definition of Done

A story is **Done** only when every item below is true. It applies to every story; each story
also has its own acceptance criteria (Given-When-Then) in Jira.

1. All acceptance criteria of the story pass, checked by someone other than the author.
2. Code is on a feature branch and merged into `main` through a pull request.
3. The pull request was reviewed and approved by at least one teammate.
4. CI is green: `ruff check .` has no errors, all pytest tests pass, coverage is 80% or more,
   all Gherkin scenarios pass and the Docker image builds.
5. New behaviour has tests: unit tests for rules, and a Gherkin scenario when the story
   changes a booking rule.
6. The change is deployed and checked on the live URL.
7. The Jira story is moved to Done and linked to its pull request.
8. Any AI help used for the story is recorded in `docs/ai-log.md` with how it was verified.
