# Railway Hazard Detection & Evidence Management

A lightweight prototype using Ultralytics YOLO, Gradio and SQLite to detect candidate objects in railway images, preserve original/annotated image artifacts, and record detection metadata.

## Important limitation
YOLO can only detect classes represented in the weights it loads. If `models/best.pt` was trained only for animals, it will not reliably detect landslides, rockfalls, flooding or debris. Add labelled railway-hazard data, train/fine-tune a model, and evaluate per-class precision/recall before claiming those capabilities. A no-detection result never proves a track is safe. This prototype is not certified for railway operation and must not control trains.

## Features
- Existing local YOLO `.pt` model inference.
- Gradio image-upload interface.
- SQLite user, detection-run and detection tables.
- Original and annotated images stored separately.
- PBKDF2 password hashing for the starter login.
- Conservative review status for all runs.
- Pytest, Docker and Jenkins starter configuration.

## Layout
```text
railway-hazard-detection/
├── app.py
├── auth.py
├── database.py
├── detector.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── Jenkinsfile
├── README.md
├── models/                 # local model weights; don't commit large files
├── data/                   # SQLite database; runtime only
├── artifacts/
│   ├── originals/
│   └── annotated/
└── tests/
    ├── test_auth.py
    └── test_database.py
```

## Colab setup
```python
!git clone https://github.com/YOUR_USERNAME/railway-hazard-detection.git
%cd railway-hazard-detection
!pip install -r requirements.txt
```
Upload your actual trained weights to `models/best.pt`, or mount Drive and set `MODEL_PATH` to the Drive path. Create `.env` from `.env.example`; use Colab Secrets for credentials. Never commit `.env`, passwords, images, database files or model weights.

Run:
```python
!python app.py
```
For a temporary Colab demo, change the final `demo.launch()` to `demo.launch(share=True)`. Do not expose a public demo with default credentials.

## Local run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

## Accuracy plan
1. Print and inspect `model.names`; document exactly which classes the model knows.
2. Create a labelled validation set with animal, landslide, rockfall, debris, flood, harmless scenes and hard cases (night, rain, blur, occlusion).
3. Split by camera/location/session to reduce leakage.
4. Measure per-class precision, recall, F1, confusion matrix and latency.
5. Tune per-class confidence thresholds using validation data only.
6. Review false negatives; low-confidence and uncertain scenes should be escalated.
7. Add track-region/obstruction reasoning only after track geometry or suitable segmentation labels are available.

## Storage
SQLite stores metadata and file paths; images are saved separately under `artifacts/`. Mount persistent volumes for `/app/data` and `/app/artifacts` when deploying containers. For multi-replica production use PostgreSQL and object storage (such as S3), with access control, encryption, retention and backups.

## CI/CD
The Jenkinsfile runs pytest, invokes SonarQube and then builds/pushes an image. Configure Jenkins SonarQube server name `sonarqube`, Docker credential ID `dockerhub-credentials`, and set `DOCKERHUB_REPO`. Add a SonarQube webhook to Jenkins for `waitForQualityGate`. Configure SNS notifications in Jenkins `post { failure { ... } }` only after AWS credentials/permissions and notification policy are set.

## Security and production gaps
The included login is a minimal learning baseline, not a complete internet-facing identity system. Add session expiry, CSRF protection, rate limiting, account administration, HTTPS/reverse proxy and secure secret management before public deployment. Email alert variables are placeholders; SMTP sending is not implemented in this starter. Keep secrets in Jenkins credentials/Kubernetes Secrets or an external secret manager, never Git.
