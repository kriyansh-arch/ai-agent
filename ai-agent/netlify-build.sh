#!/usr/bin/env sh
# Netlify build: copy index.html and inject backend URL into a script tag.
# Set Netlify env var BACKEND_URL to your Render/Railway API URL (e.g. https://ai-agent-xxx.onrender.com).
set -e
mkdir -p dist
BACKEND="${BACKEND_URL:-__BACKEND_URL__}"
# Inject BACKEND_URL so the frontend knows where the API is (replace placeholder in HTML)
sed "s|__BACKEND_URL__|$BACKEND|g" index.html > dist/index.html
echo "Built with BACKEND_URL=$BACKEND"
