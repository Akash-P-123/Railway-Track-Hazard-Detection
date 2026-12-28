# Railway Track Hazard Detection System

## 1. Project Overview

A computer-vision-based prototype designed to identify potential
obstructions and hazards on railway tracks using image analysis.

The application provides:
- Image upload and analysis.
- Object detection using an Ultralytics YOLO model.
- Annotated image generation.
- User authentication.
- SQLite-based detection history.
- Original and processed image storage.

This is an educational prototype, not a certified railway safety
or train-control system.

## 2. Technology Stack

- Python
- Ultralytics YOLO
- OpenCV
- Gradio
- SQLite
- Docker
- Jenkins
- SonarQube
- Docker Hub
- Kubernetes
- Argo CD

## 3. Project Structure

application/
├── app.py
├── auth.py
├── database.py
├── detector.py
├── requirements.txt
├── Dockerfile
├── .env.example
├── .gitignore
├── .dockerignore
├── models/
├── data/
├── artifacts/
└── tests/

## 4. Local Setup

Create a virtual environment:

    python -m venv .venv

Activate it on Linux:

    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Create your local environment file:

    cp .env.example .env

Edit .env and configure the required values.

Ensure the model configured in MODEL_PATH is available before
running image inference.

Start the application:

    python app.py

## 5. Model Limitations

The current project uses a pretrained COCO object-detection model.
It has not been trained specifically for railway hazards.

Standard COCO classes do not include railway-specific categories
such as landslides, rockfalls or flooded tracks.

Therefore, detections must not be interpreted as confirmed
railway hazards or as proof that a track is clear.

Future work includes collecting representative railway images,
training or fine-tuning a suitable lightweight model, and
evaluating precision, recall, F1-score and false negatives.

## 6. Data Storage

Original images and annotated images should be stored separately.

SQLite stores application users and detection metadata.
Generated images and model files are stored outside the database.

Do not commit real user data, database files or model weights.

## 7. Testing

Run the unit tests:

    pytest -v

## 8. Docker

Build the image from the repository root:

    docker build -t railway-hazard-detection:local ./application

Run the container:

    docker run --rm -p 7860:7860 railway-hazard-detection:local

Open:

    http://localhost:7860

For persistent data, mount appropriate data and artifact volumes.
The model must also be supplied through a suitable mounted path
or downloaded using a configured model-management process.

## 9. CI/CD

Jenkins will:
1. Check out the GitHub repository.
2. Install dependencies.
3. Run unit tests.
4. Perform SonarQube analysis.
5. Build the Docker image.
6. Push the image to Docker Hub.

The deployment directory at the repository root will later
contain Kubernetes manifests monitored by Argo CD.

## 10. Security Notes

- Never commit .env files or real credentials.
- Use Jenkins Credentials for CI/CD secrets.
- Use password hashing rather than storing plain-text passwords.
- Configure HTTPS and appropriate session protections before
  exposing the application publicly.

## 11. Disclaimer

This project is for educational and demonstration purposes.
It must not be used as the sole basis for railway operational
or safety decisions.
