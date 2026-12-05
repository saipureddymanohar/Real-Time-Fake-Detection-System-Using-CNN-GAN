import html
import os
from pathlib import Path

import gradio as gr

import appv2


ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
USER_USERNAME = os.environ.get("USER_USERNAME", "user")
USER_PASSWORD = os.environ.get("USER_PASSWORD")

if not ADMIN_PASSWORD or not USER_PASSWORD:
    raise RuntimeError(
        "Set ADMIN_PASSWORD and USER_PASSWORD in the Space's private settings."
    )

if appv2.audio_model is None or appv2.image_model is None:
    raise RuntimeError("Both inference models must load before the Space can serve.")

AUTH_USERS = [
    (ADMIN_USERNAME, ADMIN_PASSWORD),
    (USER_USERNAME, USER_PASSWORD),
]
AUTH_MESSAGE = (
    "Public demo login: "
    f"{html.escape(USER_USERNAME)} / {html.escape(USER_PASSWORD)}"
)


def _classify(classifier, file_path):
    if not file_path:
        raise gr.Error("Choose a file to analyze.")

    result = classifier(file_path, Path(file_path).name)
    if "error" in result:
        raise gr.Error(result["error"])
    return {key: value for key, value in result.items() if key != "file_url"}


def classify_image(file_path):
    return _classify(appv2.classify_image, file_path)


def classify_audio(file_path):
    return _classify(appv2.classify_audio, file_path)


def classify_video(file_path):
    return _classify(appv2.classify_video, file_path)


with gr.Blocks(title="Real-Time Fake Detection") as demo:
    gr.Markdown(
        "# Real-Time Fake Detection\n"
        "Analyze image, audio, or video files with the project's trained models."
    )

    with gr.Tab("Image"):
        image_file = gr.File(
            label="Image",
            file_types=[".jpg", ".jpeg", ".png", ".bmp", ".gif"],
            type="filepath",
        )
        image_button = gr.Button("Analyze image", variant="primary")
        image_result = gr.JSON(label="Result")
        image_button.click(classify_image, inputs=image_file, outputs=image_result)

    with gr.Tab("Audio"):
        audio_file = gr.File(
            label="Audio",
            file_types=[".wav", ".mp3", ".m4a", ".flac", ".ogg"],
            type="filepath",
        )
        audio_button = gr.Button("Analyze audio", variant="primary")
        audio_result = gr.JSON(label="Result")
        audio_button.click(classify_audio, inputs=audio_file, outputs=audio_result)

    with gr.Tab("Video"):
        video_file = gr.File(
            label="Video",
            file_types=[".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv"],
            type="filepath",
        )
        video_button = gr.Button("Analyze video", variant="primary")
        video_result = gr.JSON(label="Result")
        video_button.click(classify_video, inputs=video_file, outputs=video_result)


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", "7860")),
        auth=AUTH_USERS,
        auth_message=AUTH_MESSAGE,
    )
