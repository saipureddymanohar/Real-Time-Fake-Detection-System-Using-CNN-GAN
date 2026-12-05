---
title: Real-Time Fake Detection
sdk: gradio
app_file: app_space.py
python_version: "3.10"
---

#  🎭  Real-Time-Fake-Detection-System-Using-CNN-GAN
AI-powered Deepfake Detection Web Application developed using Python, Flask, TensorFlow, CNN, OpenCV, and Librosa for detecting manipulated audio, image, and video content. The system utilizes Convolutional Neural Networks (CNN) for image classification, MFCC-based audio feature extraction for voice analysis, and OpenCV frame processing for video deepfake detection with real-time prediction capabilities through a secure Flask-based web interface.

---

# 📌 Publication

📖 Published in **Global Conference on Computational Mathematics and Intelligent Engineering Applications (GCCMIEA 2025)**

- **Paper Title:** Real Time Fake Detection System Using CNN, GAN
- **ISBN:** 978-81-996153-6-6

---

# 📝 Abstract

The rapid advancement of artificial intelligence has led to the widespread creation of deepfake images, videos, and synthetic audio, posing serious threats to digital security, privacy, and public trust.

This project proposes a **Real-Time Multimodal Deepfake Detection System** capable of detecting fake content in images, videos, and audio files using CNN, GAN discriminator features, MFCC feature extraction, and LSTM-based audio analysis.

The system provides real-time predictions with confidence scores and supports applications in:
- Digital Forensics
- Cybersecurity
- Media Verification
- Fake Content Classification

---

# 🚀 Features

✅ Image Deepfake Detection  
✅ Audio Deepfake Detection  
✅ Video Deepfake Detection  
✅ CNN-based Classification  
✅ MFCC Audio Feature Extraction  
✅ GAN-based Feature Analysis  
✅ Real-Time Prediction  
✅ Confidence Score Generation  
✅ Flask Web Application  
✅ Secure File Upload System  

---

# 🛠 Technologies Used

## Frontend
- HTML5
- CSS3
- Bootstrap
- JavaScript

## Backend
- Python
- Flask

## AI / Deep Learning
- TensorFlow
- Keras
- CNN (Convolutional Neural Network)
- GAN (Generative Adversarial Network)
- LSTM

## Libraries
- OpenCV
- Librosa
- NumPy
- Pillow
- Scikit-learn
- Matplotlib

---

# 🧠 AI Models Used

| Media Type | Algorithm / Model |
|------------|-------------------|
| Images | CNN |
| Audio | MFCC + CNN + LSTM |
| Video | CNN + OpenCV |
| GAN Detection | GAN Discriminator Features |

---

# 📂 Project Structure

```text
deepfake-detection-system/
│
├── appv2.py
├── app_space.py
├── requirements.txt
├── packages.txt
├── audio/
│   └── deepfake_audio_model.pkl
├── image/
│   └── best_model_image_2.keras
├── templates/
│   ├── index.html
│   └── login.html
├── Dockerfile
└── docker-compose.prod.yml
```

---

# ⚙️ Installation

## 1️⃣ Clone Repository

```bash
git clone https://github.com/yourusername/deepfake-detection-system.git
```

## 2️⃣ Navigate to Project Folder

```bash
cd deepfake-detection-system
```

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

## 4️⃣ Run Locally

Set `SECRET_KEY`, `ADMIN_PASSWORD`, and `USER_PASSWORD` in your shell before starting the Flask app; `.env` is loaded automatically by Docker Compose, not by `python appv2.py`. The demo account is configured locally and shown on the login screen; no default password is committed.

```bash
python appv2.py
```

## Run in Docker

Copy `.env.example` to `.env`, fill in all blank values, then run:

```bash
docker compose -f docker-compose.prod.yml up --build
```

Open `http://localhost:5000`. The `/health` endpoint reports healthy only after both inference models load. Docker Compose keeps uploaded files in a persistent volume.

## Free public deployment (Hugging Face Spaces)

This repository is configured as a Gradio Space. A free personal Hugging Face account in good standing (verified email and at least 30 days old) can host up to two ZeroGPU Spaces. Create one at [huggingface.co/new-space](https://huggingface.co/new-space):

1. Select the **Gradio** SDK, **ZeroGPU** hardware, and **Public** visibility.
2. Push this repository's current files, including both model files, to the new Space repository. The Space repository is separate from GitHub; follow the clone/push instructions shown by Hugging Face.
3. In the Space's **Settings → Variables and secrets**, add `ADMIN_PASSWORD` and `USER_PASSWORD`. These are private settings; do not put their values in Git. The demo account is displayed on the login screen; the admin password is not.
4. Wait for the Space build to finish and open its public URL.

ZeroGPU Spaces support Gradio, but this app's TensorFlow/scikit-learn inference runs on CPU and does not request a GPU. Image/audio inference should run within the free instance's resources; video inference samples up to 100 frames synchronously and may be slow. Free Spaces sleep after about 48 hours without activity, and uploaded files are temporary. ZeroGPU GPU quota is not used by this CPU-only app. See [ZeroGPU eligibility and limits](https://huggingface.co/docs/hub/spaces-zerogpu) and [hardware details](https://huggingface.co/docs/hub/spaces-gpus). This repository change does not create or publish a live service.

For detailed setup and runtime limitations, see [DEPLOYMENT_COMPLETE_GUIDE.md](DEPLOYMENT_COMPLETE_GUIDE.md).

---

# 📸 Application Screenshots

## 🔹 Dashboard

![Dashboard](ef494704-d35c-42d4-88d4-685164da8c68.png)

---

## 🔹 Audio Deepfake Detection

![Audio Detection](17e07973-0171-41ab-8637-5218459c4d2a.png)

---

## 🔹 Video Deepfake Detection

![Video Detection](56d04207-4503-4d3c-a8b7-8175712158f3.png)

---

## 🔹 Video Analysis Result

![Video Analysis](90ff6e5c-1003-4dfc-b6d2-fe756b9e62e0.png)

---

# 🔄 System Workflow

```text
User Uploads Media
        ↓
Media Type Detection
        ↓
Preprocessing
        ↓
Feature Extraction
        ↓
Deep Learning Model
        ↓
Prediction Generation
        ↓
Real / Fake Classification
        ↓
Confidence Score Display
```

---

# 📊 Supported File Formats

## Audio
- WAV
- MP3
- FLAC
- OGG

## Images
- JPG
- PNG
- JPEG

## Videos
- MP4
- AVI
- MOV
- MKV

---

# 📈 Results

- Real-time fake detection with confidence score
- Frame-level video analysis
- Audio spoofing detection
- CNN-based image classification
- GAN-generated media identification

---

# 🔮 Future Enhancements

- Real-time webcam detection
- Cloud deployment (AWS/Azure)
- Mobile application support
- Improved GAN detection accuracy
- User authentication system
- API integration

---

# 🏆 Conference Publication

### 📚 GCCMIEA 2025 Publication

**Title:** Real Time Fake Detection System Using CNN, GAN

**Authors:**
- Saipureddy Manohar
- Mrs. K. Gowthami Prasanthi

**Conference:**
Global Conference on Computational Mathematics and Intelligent Engineering Applications (GCCMIEA 2025)

---

# 👨‍💻 Author

### Manohar  
MCA Final Year Student  
Vignan’s Institute of Information Technology(A)

---

# 📌 GitHub Topics

```text
deepfake-detection
artificial-intelligence
machine-learning
deep-learning
tensorflow
keras
cnn
gan
python
flask
opencv
computer-vision
audio-processing
mfcc
lstm
video-processing
cybersecurity
fake-content-detection
ai-project
web-application
```

---

# 📄 License

This project is licensed under the MIT License.

---
