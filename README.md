Mena Cloud
===========

Minimal scaffold for the Mena Cloud project: Express backend + React frontend with Docker and Docker Compose.

Quick start (development):

1. Install dependencies for backend and frontend locally if you want to run without Docker.

2. To build and run with Docker Compose (local build):

   docker compose build
   docker compose up -d

3. To run using prebuilt images (recommended for servers):

   - Configure .env from .env.example if you want to pin image tags.
   - docker compose -f docker-compose.prod.yml up -d

Images are published to GitHub Container Registry by CI when changes are pushed to main (see .github/workflows/build-and-push.yml). The workflow logs in to ghcr.io and pushes backend and frontend images as:

  ghcr.io/<owner>/mena-cloud-backend:latest
  ghcr.io/<owner>/mena-cloud-frontend:latest

Server deploy notes:

- On your server: clone the repo and either build locally or use the prod compose file.
- Example (using images published by CI):

    cp .env.example .env
    docker compose -f docker-compose.prod.yml up -d

Security / credentials:

- CI uses the repository's GITHUB_TOKEN to authenticate to GHCR. Ensure Actions have write permission to packages for publishing, or provide a PAT in secrets if needed.

Contributing:

This is an initial scaffold to get started. Contributions to add cloud integrations, orchestration, auth, and CI/CD are welcome.
