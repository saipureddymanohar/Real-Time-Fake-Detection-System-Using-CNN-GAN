# Free public deployment: Hugging Face Spaces

The Space runs `app_space.py` with Gradio and reuses the repository's existing TensorFlow image model, scikit-learn audio model, and video classifier. This is the free deployment path; the former paid Render Blueprint has been removed.

## Eligibility and setup

Hugging Face currently permits free personal accounts in good standing to host up to two ZeroGPU Spaces. The account must have a verified email and be at least 30 days old. ZeroGPU Spaces require the Gradio SDK; CPU inference is supported here, but the app does not call `@spaces.GPU`.

1. Create a Space at [huggingface.co/new-space](https://huggingface.co/new-space). Choose **Gradio**, **ZeroGPU**, and **Public** visibility.
2. Push the current project files from this repository to the new Space's separate Git repository. Include `app_space.py`, `appv2.py`, `packages.txt`, `requirements.txt`, `audio/deepfake_audio_model.pkl`, and `image/best_model_image_2.keras`. The `README.md` Space metadata selects the Gradio entry point and Python version.
3. In the Space's **Settings → Variables and secrets**, set `ADMIN_PASSWORD` and `USER_PASSWORD`. Optionally set `ADMIN_USERNAME` and `USER_USERNAME`. Keep password values in the private settings only; never commit them.
4. Wait for the Space build and application startup to complete, then open the HTTPS URL displayed by Hugging Face.

The app's authentication prompt displays the demo username and password from the Space environment by design. The admin password is never displayed. To change either account, update the corresponding private Space setting and restart the Space.

## Free-tier behavior and limitations

- ZeroGPU is supported by Gradio Spaces. This app's TensorFlow/scikit-learn inference runs on CPU and does not request a GPU, so its predictions do not consume ZeroGPU's daily GPU quota.
- The ZeroGPU plan is conditional on account eligibility. Hugging Face's documentation states that creating a new CPU Basic compute Space requires a paid plan even though CPU Basic has no hourly compute charge; choose ZeroGPU for this free deployment.
- Video inference synchronously samples up to 100 frames, so it may be slow or hit request timeouts under free CPU resources. This setup is best treated as a low-traffic demo, not a high-availability production service.
- Free Spaces sleep after about 48 hours without activity; the first visit after sleep starts the app again. Startup loads both models and can take time.
- Uploaded files are temporary and do not survive Space restarts. The model files are part of the Space repository.
- Do not upload sensitive media: the Space is public, account credentials are shared through a login page, and the free tier has no persistent upload storage.

Official references: [Create a Space](https://huggingface.co/new-space), [ZeroGPU eligibility and quotas](https://huggingface.co/docs/hub/spaces-zerogpu), [Spaces hardware](https://huggingface.co/docs/hub/spaces-gpus), and [Space README configuration](https://huggingface.co/docs/hub/spaces-config-reference).

## Local Docker run

The Flask/Gunicorn Docker setup remains available for local production-mode checks:

1. Copy `.env.example` to `.env` and fill in the secret key and both account passwords.
2. Run `docker compose -f docker-compose.prod.yml up --build -d`.
3. Check `http://localhost:5000/health`; it returns `200` only after both models load.
4. Stop with `docker compose -f docker-compose.prod.yml down`.

Docker Compose keeps uploads in a local named volume. Use one Gunicorn worker because every worker would load another copy of both models.
