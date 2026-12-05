# Production deployment

The application is a Flask site served by Gunicorn. It loads the audio pickle model and TensorFlow image model when the web process starts. The Docker image includes the application, templates, and both model files; uploaded media is stored separately.

## Recommended: Render Blueprint

`render.yaml` defines a Render web service, health check, generated Flask session key, and persistent upload disk. The configured 2 CPU / 4 GB instance is intended to provide enough memory for TensorFlow inference; check current pricing and resource limits before creating it.

1. Push this repository to the branch you intend to deploy.
2. In Render, create a Blueprint from the GitHub repository and select `render.yaml`.
3. Enter a private value for `ADMIN_PASSWORD` when prompted. Render generates `SECRET_KEY`; do not commit secrets into the repository.
4. Create the service and wait until `/health` reports `200`. The Render dashboard provides its public HTTPS URL.

The site retains its existing login form and fixed-user model. The public demo account defaults to `user` / `123456#user` and is displayed on the login page; do not use it for sensitive data. The displayed value follows `USER_USERNAME` and `USER_PASSWORD` if changed. The admin password is entered privately in Render. The local admin default is for development only.

## Docker Compose

For local production-mode testing or a Docker host:

1. Copy `.env.example` to `.env`.
2. Replace `SECRET_KEY` and `ADMIN_PASSWORD` with unique values. The user demo password is intentionally public and displayed on the login page.
3. Build and start the service:

   ```bash
   docker compose -f docker-compose.prod.yml up --build -d
   ```

4. Check `http://localhost:5000/health` and visit `http://localhost:5000`.
5. Stop it with:

   ```bash
   docker compose -f docker-compose.prod.yml down
   ```

Compose stores uploads in a named volume. The models are baked into the image and do not require a separate mounted directory.

## Runtime requirements and limitations

- The container uses one Gunicorn worker because each worker loads its own copy of both models. It needs a CPU-based Linux container with at least 4 GB RAM recommended for model loading and inference.
- Video detection samples up to 100 frames synchronously and may take a long time. Gunicorn's default timeout is set to 600 seconds. Large uploads also need adequate disk space and a hosting provider that accepts the configured 500 MB request limit.
- `/health` returns `200` only when both models loaded; a missing or incompatible model keeps the service unhealthy.
- Uploaded files are user-provided and persisted by the deployment disk. Configure an appropriate retention/cleanup policy before accepting public traffic.
- Render persistent disks are limited to one service instance and disable zero-downtime deploys; this setup intentionally runs a single instance.
- This configuration does not create a hosting account, select a custom domain, or publish a live service. Those steps must be completed in the hosting provider's dashboard.
