from flask import Flask, render_template, request, jsonify, send_from_directory, session, redirect, url_for
from functools import wraps
import os
import numpy as np
import pickle
import librosa
import tensorflow as tf
from PIL import Image
from werkzeug.utils import secure_filename
import json
import uuid
from datetime import datetime
import cv2

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.environ.get(
    'UPLOAD_FOLDER', os.path.join(os.path.dirname(__file__), 'uploads')
)
app.config['MAX_CONTENT_LENGTH'] = int(
    os.environ.get('MAX_CONTENT_LENGTH', 500 * 1024 * 1024)
)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed extensions
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a', 'flac', 'ogg'}
ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp', 'gif'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv'}

# Load models
audio_model = None
image_model = None

def load_audio_model():
    global audio_model
    try:
        model_path = os.path.join(os.path.dirname(__file__), 'audio', 'deepfake_audio_model.pkl')
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                audio_model = pickle.load(f)
            print("✅ Audio model loaded successfully")
        else:
            print("⚠️ Audio model not found at", model_path)
    except Exception as e:
        print(f"Error loading audio model: {e}")

def load_image_model():
    global image_model
    try:
        model_path = os.path.join(os.path.dirname(__file__), 'image', 'best_model_image_2.keras')
        if os.path.exists(model_path):
            image_model = tf.keras.models.load_model(model_path)
            print("✅ Image model loaded successfully")
        else:
            print("⚠️ Image model not found at", model_path)
    except Exception as e:
        print(f"Error loading image model: {e}")

# Load models on startup
load_audio_model()
load_image_model()

def extract_audio_features(file_path):
    """Extract MFCC features from audio file"""
    try:
        audio, sample_rate = librosa.load(file_path, sr=None)
        mfccs = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
        return np.mean(mfccs.T, axis=0)
    except Exception as e:
        raise Exception(f"Error extracting audio features: {str(e)}")

def classify_audio(file_path, stored_filename):
    """Classify audio file as real or fake"""
    if audio_model is None:
        return {"error": "Audio model not loaded"}
    
    try:
        features = extract_audio_features(file_path)
        prediction = audio_model.predict([features])
        
        # Assuming binary classification (0=Real, 1=Fake)
        is_fake = prediction[0] > 0.5
        confidence = float(np.max(prediction)) if hasattr(prediction, '__iter__') else float(prediction)
        
        return {
            "label": "Fake" if is_fake else "Real",
            "confidence": confidence,
            "filename": os.path.basename(file_path),
            "file_url": f"/uploads/{stored_filename}"
        }
    except Exception as e:
        return {"error": str(e)}

def classify_image(file_path, stored_filename):
    """Classify image as real or fake"""
    if image_model is None:
        return {"error": "Image model not loaded"}
    
    try:
        img = Image.open(file_path).convert('RGB')
        img = img.resize((256, 256))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        prediction = image_model.predict(img_array, verbose=0)[0][0]
        
        if prediction >= 0.5:
            label = 'Real'
            confidence = float(prediction)
        else:
            label = 'Fake'
            confidence = float(1 - prediction)
        
        return {
            "label": label,
            "confidence": confidence,
            "filename": os.path.basename(file_path),
            "file_url": f"/uploads/{stored_filename}"
        }
    except Exception as e:
        return {"error": str(e)}

def classify_frame_array(img_array_rgb):
    """
    Classify a raw numpy frame (H x W x 3, uint8, RGB) as real or fake.
    Returns (label: str, confidence: float) or raises on error.
    """
    img = Image.fromarray(img_array_rgb).resize((256, 256))
    arr = np.array(img) / 255.0
    arr = np.expand_dims(arr, axis=0)
    prediction = image_model.predict(arr, verbose=0)[0][0]
    if prediction >= 0.5:
        return 'Real', float(prediction)
    else:
        return 'Fake', float(1 - prediction)

def classify_video(file_path, stored_filename, fake_threshold=0.10, max_frames=100):
    """
    Classify a video as real or fake by sampling frames and running
    each through the image deepfake model.

    A video is marked FAKE if the fraction of fake frames >= fake_threshold (default 10%).

    Args:
        file_path:        Absolute path to the uploaded video file.
        stored_filename:  UUID-based filename used for the /uploads/ URL.
        fake_threshold:   Fraction of frames that must be fake to label video as fake (0.0–1.0).
        max_frames:       Maximum number of evenly-sampled frames to analyse (caps cost).

    Returns a dict with:
        label, confidence, filename, file_url,
        total_frames_sampled, fake_frames_count, real_frames_count, fake_frame_ratio
    """
    if image_model is None:
        return {"error": "Image model not loaded"}

    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        return {"error": f"Could not open video file: {os.path.basename(file_path)}"}

    try:
        total_video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_video_frames <= 0:
            return {"error": "Could not determine frame count for video"}

        # Build a list of evenly-spaced frame indices to sample
        sample_count = min(max_frames, total_video_frames)
        if sample_count <= 0:
            return {"error": "Video contains no frames"}

        frame_indices = np.linspace(0, total_video_frames - 1, sample_count, dtype=int).tolist()

        fake_count = 0
        real_count = 0
        fake_confidences = []
        real_confidences = []

        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if not ret:
                continue  # skip unreadable frames

            # OpenCV reads BGR; convert to RGB for PIL / model
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            try:
                label, confidence = classify_frame_array(frame_rgb)
                if label == 'Fake':
                    fake_count += 1
                    fake_confidences.append(confidence)
                else:
                    real_count += 1
                    real_confidences.append(confidence)
            except Exception:
                # If a single frame fails, skip it rather than aborting
                continue

        frames_analysed = fake_count + real_count
        if frames_analysed == 0:
            return {"error": "No frames could be analysed from the video"}

        fake_ratio = fake_count / frames_analysed
        is_fake = fake_ratio >= fake_threshold

        # Overall confidence: average confidence of the winning class across its frames
        if is_fake:
            overall_confidence = float(np.mean(fake_confidences)) if fake_confidences else 0.5
        else:
            overall_confidence = float(np.mean(real_confidences)) if real_confidences else 0.5

        return {
            "label": "Fake" if is_fake else "Real",
            "confidence": overall_confidence,
            "filename": os.path.basename(file_path),
            "file_url": f"/uploads/{stored_filename}",
            "total_frames_sampled": frames_analysed,
            "fake_frames_count": fake_count,
            "real_frames_count": real_count,
            "fake_frame_ratio": round(fake_ratio * 100, 2),  # percentage
            "fake_threshold_pct": fake_threshold * 100
        }

    except Exception as e:
        return {"error": str(e)}
    finally:
        cap.release()

def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

DEMO_USERNAME = os.environ.get('USER_USERNAME', 'user')
DEMO_PASSWORD = os.environ.get('USER_PASSWORD')

# Fixed user accounts can be configured through environment variables.
USERS = {
    username: password
    for username, password in (
        (
            os.environ.get('ADMIN_USERNAME', 'admin'),
            os.environ.get('ADMIN_PASSWORD')
        ),
        (DEMO_USERNAME, DEMO_PASSWORD)
    )
    if username and password
}

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            if request.method == 'POST':
                return jsonify({"error": "Unauthorized"}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET'])
def login():
    """Render the login page"""
    if 'username' in session:
        return redirect(url_for('index'))
    return render_template(
        'login.html',
        demo_username=DEMO_USERNAME,
        demo_password=DEMO_PASSWORD
    )

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle login API request"""
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    # Check credentials
    if username in USERS and USERS[username] == password:
        session['username'] = username
        return jsonify({"message": "Login successful"}), 200
    else:
        return jsonify({"error": "Invalid username or password"}), 401

@app.route('/logout')
def logout():
    """Handle logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/uploads/<filename>')
def download_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/health')
def health():
    models_ready = audio_model is not None and image_model is not None
    status = 200 if models_ready else 503
    return jsonify({
        "status": "ok" if models_ready else "unavailable",
        "models_ready": models_ready
    }), status

@app.route('/api/detect-audio', methods=['POST'])
@login_required
def detect_audio():
    """Handle audio file upload and detection"""
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400
    
    files = request.files.getlist('files')
    results = []
    
    for file in files:
        if file.filename == '':
            continue
        
        if not allowed_file(file.filename, ALLOWED_AUDIO_EXTENSIONS):
            results.append({
                "filename": file.filename,
                "error": "Invalid file format. Allowed: " + ", ".join(ALLOWED_AUDIO_EXTENSIONS)
            })
            continue
        
        try:
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}_{int(datetime.now().timestamp() * 1000)}.{file_ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            result = classify_audio(filepath, unique_filename)
            results.append(result)
        except Exception as e:
            results.append({"filename": file.filename, "error": str(e)})
    
    return jsonify({"results": results})

@app.route('/api/detect-image', methods=['POST'])
@login_required
def detect_image():
    """Handle image file upload and detection"""
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400
    
    files = request.files.getlist('files')
    results = []
    
    for file in files:
        if file.filename == '':
            continue
        
        if not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):
            results.append({
                "filename": file.filename,
                "error": "Invalid file format. Allowed: " + ", ".join(ALLOWED_IMAGE_EXTENSIONS)
            })
            continue
        
        try:
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}_{int(datetime.now().timestamp() * 1000)}.{file_ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            result = classify_image(filepath, unique_filename)
            results.append(result)
        except Exception as e:
            results.append({"filename": file.filename, "error": str(e)})
    
    return jsonify({"results": results})

@app.route('/api/detect-video', methods=['POST'])
@login_required
def detect_video():
    """Handle video file upload and deepfake detection via frame analysis"""
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400

    files = request.files.getlist('files')
    results = []

    for file in files:
        if file.filename == '':
            continue

        if not allowed_file(file.filename, ALLOWED_VIDEO_EXTENSIONS):
            results.append({
                "filename": file.filename,
                "error": "Invalid file format. Allowed: " + ", ".join(ALLOWED_VIDEO_EXTENSIONS)
            })
            continue

        try:
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}_{int(datetime.now().timestamp() * 1000)}.{file_ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)

            result = classify_video(filepath, unique_filename)
            results.append(result)
        except Exception as e:
            results.append({"filename": file.filename, "error": str(e)})

    return jsonify({"results": results})

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({"error": "File is too large. Maximum size is 500MB"}), 413

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)