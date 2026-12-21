NOVA AI ARCHITECT — ஒரே Android App Source Project

இந்த project-ல் உள்ள நான்கு workspace-கள்:
1. AI Building Generator — image API integration உள்ளது; server model/key configuration அவசியம்.
2. 3D Design Studio — basic parametric GLB concept model உருவாக்கும்; prompt-ஐ AI geometry-ஆக மாற்றாது.
3. Render & Video — video job interface மட்டும்; actual provider adapter இல்லை.
4. Virtual Walkthrough — Three.js viewer-ல் GLB concept model-ஐ load செய்து move/look செய்யலாம்.

இது APK அல்ல; Android Studio / GitHub Actions மூலம் build செய்ய வேண்டிய source project.

Backend:
- /health
- /design-brief
- /generate-image (OPENAI_API_KEY + OPENAI_IMAGE_MODEL server environment variables தேவை)
- /generate-3d-model
- /video/jobs (provider not implemented; 503/501 expected)

பாதுகாப்பு:
- API key-ஐ APK-க்குள் சேர்க்க வேண்டாம்.
- Paid API access/billing-ஐ parent/guardian அல்லது அனுமதிக்கப்பட்ட பெரியவர் கவனிக்க வேண்டும்.
- Demo GLB construction-ready plan அல்ல.

APK Build:
APK_BUILD_TA.txt-ஐப் பார்க்கவும்.

V6 UPDATE: Added all-project JSON backup and import/restore, and fixed a stray JavaScript token in the local-project section. See PROJECT_BACKUP_RESTORE_TA.txt.

V7: Cloud Sync test module details: CLOUD_SYNC_TA.txt. Requires HTTPS backend and NOVA_SYNC_API_TOKEN.
