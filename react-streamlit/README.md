# React + Streamlit hello world

A minimal React page that gets its greeting from a Python endpoint hosted by
Streamlit.

## Run locally

Open two terminals in this folder.

### Streamlit backend

```powershell
py -m pip install -r backend\requirements.txt
py -m streamlit run backend\asgi_app.py
```

### React frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the frontend terminal (usually
`http://localhost:5173`). Vite proxies `/api` requests to Streamlit on port
8501.
