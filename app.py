"""The app that web servers load: `uvicorn app:app` on a laptop, and Vercel."""

from slh.server import make_app

app = make_app()
