
import re
import streamlit as st

from core.supabase_client import (
    get_supabase,
    get_admin_supabase
)


def sign_up(full_name, username, email, password):

    full_name = full_name.strip()
    username = username.strip().lower()
    email = email.strip().lower()

    if not all([full_name, username, email, password]):
        raise ValueError("Please complete all fields.")

    if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
        raise ValueError(
            "Username must contain 3-30 letters, "
            "numbers or underscores."
        )

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    supabase = get_supabase()

    response = supabase.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name,
                "username": username
            }
        }
    })

    return response


def resolve_username(username):

    username = username.strip().lower()

    if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
        return None

    admin = get_admin_supabase()

    response = admin.rpc(
        "resolve_login_email",
        {"p_username": username}
    ).execute()

    if isinstance(response.data, str):
        return response.data

    return None


def sign_in(identifier, password):

    identifier = identifier.strip().lower()

    if not identifier or not password:
        raise ValueError(
            "Please enter your email or username "
            "and password."
        )

    if "@" in identifier:

        email = identifier

    else:

        email = resolve_username(identifier)

        if not email:
            raise ValueError(
                "Invalid login credentials."
            )

    supabase = get_supabase()

    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if not response.user or not response.session:
        raise ValueError("Authentication failed.")

    return response.user


def get_current_user():

    supabase = get_supabase()

    try:

        session = supabase.auth.get_session()

        if session is None:
            return None

        response = supabase.auth.get_user()

        return response.user if response else None

    except Exception:
        return None


def is_authenticated():

    return get_current_user() is not None


def sign_out():

    try:

        get_supabase().auth.sign_out()

    finally:

        st.session_state.clear()
        st.rerun()
