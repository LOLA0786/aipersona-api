# Deploy AIpersona API (5 minutes, your account)
Option A — Render (free tier): render.com -> New Web Service -> upload/connect this folder (Dockerfile detected) -> deploy. Public URL: https://<name>.onrender.com
Option B — Railway: railway.app -> New Project -> Deploy from folder/Dockerfile.
Option C — Fly.io: fly launch (uses Dockerfile) -> fly deploy.
Verify: curl https://<your-url>/health ; curl -X POST https://<your-url>/v1/predict -H 'content-type: application/json' -d '{"product":"Premium atta 5kg","price":349,"market":"india","personas":500}'
Then send Terry the public URL -> Monid provider email + listing submission with live endpoint.
Note: mini engine is seeded simulation, labelled in every response. Full multi-round market = enterprise tier. Do not claim mini == full prediction quality.
