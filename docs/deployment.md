# Deployment and rollback

## How the app is deployed

1. A pull request is merged into `main` (only possible after review and a green CI run).
2. Render sees the new commit, builds the `Dockerfile` and starts the container with gunicorn.
3. Render calls `/health`; the new version only receives traffic when it answers `{"status": "ok"}`.
4. The footer of every page and `/health` show the running version.

The database is SQLite inside the container. On the free plan the disk is not kept between
deploys, so the demo data is re-created on every deploy. A real deployment would use a managed
database (e.g. PostgreSQL).

## How to roll back a bad release

**Fastest (about 1 minute):** Render dashboard → the service → **Events** → choose the last good
deploy → **Rollback**.

**Through Git (keeps history clean):**

```bash
git revert <bad-commit-sha>     # creates a new commit that undoes the bad one
git push origin <branch>        # open a PR → CI → merge → Render deploys the fixed version
```

## Releases

Releases are tagged on `main`:

```bash
git tag -a v1.0 -m "MVP: 4 epics, both key rules"
git push origin v1.0
```
