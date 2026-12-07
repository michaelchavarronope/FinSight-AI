import os

import httpx
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
TIMEOUT = 30.0


def _headers() -> dict:
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def login(email: str, password: str) -> dict | None:
    r = httpx.post(
        f"{API_BASE}/auth/login",
        data={"username": email, "password": password},
        timeout=TIMEOUT,
    )
    if r.status_code == 200:
        return r.json()
    return None


def get(path: str, params: dict | None = None) -> dict | list | None:
    try:
        r = httpx.get(f"{API_BASE}{path}", headers=_headers(), params=params, timeout=TIMEOUT)
        if r.status_code == 401:
            st.session_state.pop("token", None)
            st.rerun()
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError:
        return None


def post(path: str, json: dict | None = None, data: dict | None = None, files: dict | None = None) -> dict | None:
    try:
        r = httpx.post(
            f"{API_BASE}{path}",
            headers=_headers(),
            json=json,
            data=data,
            files=files,
            timeout=TIMEOUT,
        )
        if r.status_code == 401:
            st.session_state.pop("token", None)
            st.rerun()
        return r.json()
    except Exception:
        return None


def put(path: str, json: dict | None = None) -> dict | None:
    try:
        r = httpx.put(f"{API_BASE}{path}", headers=_headers(), json=json, timeout=TIMEOUT)
        return r.json()
    except Exception:
        return None
