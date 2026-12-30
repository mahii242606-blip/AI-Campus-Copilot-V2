
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_config(name):

    value = os.getenv(name, "").strip()

    if value:
        return value

    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


def get_supabase():
    """
    Separate authentication client for each user.
    """

    if "supabase_client" not in st.session_state:

        url = get_config("SUPABASE_URL")
        key = get_config("SUPABASE_PUBLISHABLE_KEY")

        if not url or not key:
            raise RuntimeError(
                "Supabase configuration is missing."
            )

        st.session_state.supabase_client = create_client(
            url,
            key
        )

    return st.session_state.supabase_client


def get_admin_supabase():
    """
    Backend-only privileged client.
    Never use this client for user authentication.
    """

    url = get_config("SUPABASE_URL")
    key = get_config("SUPABASE_SECRET_KEY")

    if not url or not key:
        raise RuntimeError(
            "Server authentication configuration is missing."
        )

    return create_client(url, key)
