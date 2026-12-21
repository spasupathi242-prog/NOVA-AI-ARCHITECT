NOVA BACKEND - AI IMAGE + EDITABLE GLB STARTER

Endpoints:
- GET /health
- POST /design-brief
- POST /generate-image (OpenAI Image API; server key required)
- POST /generate-3d-model (creates a basic parametric GLB concept)

Setup:
1. Python 3.10+ install.
2. Open terminal in backend folder.
3. python -m venv .venv
4. Activate venv:
   Windows: .venv\\Scripts\\activate
   Mac/Linux: source .venv/bin/activate
5. pip install -r requirements.txt
6. Copy .env.example to .env and set OPENAI_API_KEY on the server only.
7. uvicorn main:app --reload --host 0.0.0.0 --port 8000

In the Android app, set the deployed HTTPS backend URL.
For local testing, use a reachable LAN address; localhost on the phone means the phone itself.

3D LIMITATIONS:
- GLB output is a basic parametric building massing model.
- The text prompt is not yet interpreted into detailed geometry.
- It is not a construction drawing or engineering model.
- Download the .glb and open it in Blender to inspect/edit.
- Detailed doors, stairs, room layouts, furniture, materials, and AI prompt-to-CAD remain future work.
