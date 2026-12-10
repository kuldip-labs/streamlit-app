from pathlib import Path

import streamlit as st
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route


async def hello(request: Request) -> JSONResponse:
    return JSONResponse({"message": "Hello, world! From the Streamlit backend."})


backend_dir = Path(__file__).resolve().parent
app = st.App(
    str(backend_dir / "streamlit_app.py"),
    routes=[Route("/api/hello", hello, methods=["GET"])],
)
