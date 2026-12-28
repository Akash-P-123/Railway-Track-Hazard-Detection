import os, json
from pathlib import Path
from uuid import uuid4
from PIL import Image
import gradio as gr
from dotenv import load_dotenv
from database import Database
from detector import Detector

load_dotenv()
USERNAME = os.getenv("APP_USERNAME", "admin")
PASSWORD = os.getenv("APP_PASSWORD", "")
DB_PATH = os.getenv("DATABASE_PATH", "data/railway.db")
MODEL_PATH = os.getenv("MODEL_PATH", "models/best.pt")
ARTIFACT_DIR = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
CONF = float(os.getenv("CONFIDENCE_THRESHOLD", "0.35"))
HOST, PORT = os.getenv("HOST", "0.0.0.0"), int(os.getenv("PORT", "7860"))

db = Database(DB_PATH)
db.create_user_if_missing(USERNAME, PASSWORD)
(ARTIFACT_DIR / "originals").mkdir(parents=True, exist_ok=True)
(ARTIFACT_DIR / "annotated").mkdir(parents=True, exist_ok=True)
try:
    detector, model_error = Detector(MODEL_PATH, CONF), None
except Exception as exc:
    detector, model_error = None, str(exc)

def do_login(username, password):
    user = db.login(username, password)
    return user, ("Login successful." if user else "Login failed.")

def analyse(image, user):
    if not user:
        raise gr.Error("Log in before analysing images.")
    if image is None:
        raise gr.Error("Upload a railway image.")
    if detector is None:
        raise gr.Error(f"Model unavailable: {model_error}")
    token = uuid4().hex
    original = ARTIFACT_DIR / "originals" / f"{token}.png"
    annotated_path = ARTIFACT_DIR / "annotated" / f"{token}.png"
    image.convert("RGB").save(original)
    annotated, detections = detector.predict(image)
    annotated.save(annotated_path)
    status = "REVIEW_REQUIRED" if detections else "NO_DETECTION_REVIEW_REQUIRED"
    run_id = db.save_run(user["id"], original, annotated_path, detections, status)
    summary = (f"Run: {run_id}\nStatus: {status}\nCandidates: {len(detections)}\n"
               "No detection does not prove the track is clear. Human review is required.")
    return annotated, summary, json.dumps(detections, indent=2)

def show_history(user):
    if not user:
        return "Please log in first."
    return json.dumps(db.history(user["id"]), indent=2)

with gr.Blocks(title="Railway Hazard Detection") as demo:
    session = gr.State(None)
    gr.Markdown("# Railway Hazard Detection & Evidence Review")
    gr.Markdown("Research prototype. Predictions are candidate detections, not safety clearance.")
    with gr.Row():
        username = gr.Textbox(label="Username")
        password = gr.Textbox(label="Password", type="password")
        login_btn = gr.Button("Log in", variant="primary")
    login_message = gr.Markdown()
    login_btn.click(do_login, [username, password], [session, login_message])
    with gr.Tab("Analyse"):
        input_image = gr.Image(type="pil", label="Track image")
        analyse_btn = gr.Button("Run detection")
        output_image = gr.Image(label="Annotated image")
        summary = gr.Textbox(label="Result", lines=4)
        records = gr.Code(label="Detections", language="json")
        analyse_btn.click(analyse, [input_image, session], [output_image, summary, records])
    with gr.Tab("History"):
        refresh = gr.Button("Refresh history")
        history = gr.Code(label="Your recent runs", language="json")
        refresh.click(show_history, [session], [history])

if __name__ == "__main__":
    demo.launch(server_name=HOST, server_port=PORT)
