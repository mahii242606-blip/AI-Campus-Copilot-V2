
import streamlit as st

from core.auth import (
    sign_up,
    sign_in,
    get_current_user,
    sign_out
)


AUTH_CSS = """
<style>

.stApp {
    background:
        radial-gradient(
            ellipse at top left,
            rgba(109, 40, 217, 0.18),
            transparent 45%
        ),
        radial-gradient(
            ellipse at bottom right,
            rgba(37, 99, 235, 0.15),
            transparent 45%
        ),
        #080c19;
}

[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
    display: none;
}

.auth-brand {
    box-sizing: border-box;
    width: 100%;
    text-align: center;
    margin: 8px 0 20px;
    padding: 24px 16px;
    background: radial-gradient(ellipse at top, rgba(37,99,235,.16), transparent 75%), linear-gradient(145deg,#151e30,#101827);
    border: 1px solid rgba(56,189,248,.32);
    border-radius: 20px;
    box-shadow: 0 8px 30px rgba(0,0,0,.24);
}
.auth-logo {
    width: 64px;
    height: 64px;
    margin: 0 auto 12px;
    display: grid;
    place-items: center;
    font-size: 34px;
    line-height: 1;
    border-radius: 17px;
    background: linear-gradient(135deg,#0891b2,#2563eb);
    box-shadow: 0 0 22px rgba(37,99,235,.35);
}
.auth-eyebrow {
    color: #93c5fd;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 8px;
}
.auth-title {
    font-size: clamp(24px, 3vw, 34px);
    font-weight: 800;
    line-height: 1.2;
    background: linear-gradient(90deg,#67e8f9,#60a5fa);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.auth-subtitle {
    color: #a5b4cf;
    font-size: 14px;
    margin-top: 10px;
}
.auth-security {
    display: inline-block;
    margin-top: 16px;
    padding: 6px 12px;
    border-radius: 20px;
    background: rgba(56,189,248,.08);
    border: 1px solid rgba(56,189,248,.18);
    color: #bfdbfe;
    font-size: 11px;
}

/* Authentication panel: tabs, forms and footer */
.st-key-auth_access_card {
    box-sizing: border-box;
    background: linear-gradient(145deg, #151e30, #101827);
    border: 1px solid rgba(56,189,248,.30);
    border-radius: 20px;
    padding: clamp(16px, 3vw, 28px);
    box-shadow: 0 8px 30px rgba(0,0,0,.24);
}
.st-key-auth_access_card [data-baseweb="tab-list"] {
    display: flex;
    gap: 6px;
    padding: 5px;
    background: #0b1220;
    border: 1px solid #293b52;
    border-radius: 12px;
}
.st-key-auth_access_card [data-baseweb="tab"] {
    flex: 1;
    justify-content: center;
    min-height: 42px;
    border-radius: 8px;
    color: #cbd5e1;
}
.st-key-auth_access_card [data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(90deg,#0e7490,#2563eb);
    color: white !important;
    font-weight: 700;
}
.st-key-auth_access_card [data-baseweb="tab-highlight"],
.st-key-auth_access_card [data-baseweb="tab-border"] {
    display: none;
}
.st-key-auth_access_card [data-testid="stForm"] {
    background: rgba(8,14,26,.48);
    border: 1px solid #293b52;
    border-radius: 14px;
    padding: clamp(14px, 2vw, 22px);
}
.st-key-auth_access_card [data-testid="stTextInput"] input {
    background: #0b1120;
    color: #f1f5f9;
    min-height: 42px;
}
.st-key-auth_access_card [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg,#0e7490,#2563eb) !important;
    color: white !important;
    border: 1px solid rgba(96,165,250,.35);
    min-height: 46px;
    font-weight: 700;
    border-radius: 9px;
}
.st-key-auth_access_card [data-testid="stFormSubmitButton"] button:hover {
    filter: brightness(1.12);
}
.auth-footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.7;
    margin-top: 8px;
    padding-top: 16px;
    border-top: 1px solid #293b52;
}
@media (max-width: 640px) {
    .st-key-auth_access_card { padding: 14px; }
}

</style>
"""


# ==========================================
# AUTHENTICATION PAGE
# ==========================================

def render_auth_page():

    st.markdown(
        AUTH_CSS,
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown(
            """
            <div class="auth-brand">
                <div class="auth-logo">🎓</div>
                <div class="auth-eyebrow">GENERATIVE AI &bull; V2.0</div>
                <div class="auth-title">
                    AI Campus Copilot
                </div>
                <div class="auth-subtitle">
                    Your Campus. Your AI Copilot.
                </div>
                <div class="auth-security">🔒 Secure AI Learning Workspace</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(key="auth_access_card"):
            login_tab, register_tab = st.tabs(
                ["Sign In", "Create Account"]
            )

            # ==================================
            # SIGN IN
            # ==================================

            with login_tab:

                st.subheader("Welcome back")

                st.caption(
                    "Sign in to access your intelligent "
                    "academic workspace."
                )

                with st.form(
                    "login_form",
                    clear_on_submit=True
                ):

                    identifier = st.text_input(
                        "Email or username",
                        placeholder="Enter your email or username",
                        key="login_identifier"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                        key="login_password"
                    )

                    login_button = st.form_submit_button(
                        "Sign In",
                        width="stretch"
                    )

                if login_button:

                    if not identifier.strip() or not password:

                        st.warning(
                            "Please enter your email or "
                            "username and password."
                        )

                    else:

                        try:

                            with st.spinner("Signing in..."):

                                user = sign_in(
                                    identifier,
                                    password
                                )

                            if user:
                                st.rerun()

                        except Exception as error:

                             print("LOGIN ERROR:", type(error).__name__, str(error))

                             st.error(
                                "Unable to sign in. Check the VS Code terminal."
        )

            # ==================================
            # SIGN UP
            # ==================================

            with register_tab:

                st.subheader("Create your account")

                st.caption(
                    "Start your AI-powered learning journey."
                )

                with st.form(
                    "register_form",
                    clear_on_submit=True
                ):

                    full_name = st.text_input(
                        "Full name",
                        placeholder="Enter your full name",
                        key="register_full_name"
                    )

                    username = st.text_input(
                        "Username",
                        placeholder="Choose a username",
                        key="register_username"
                    )

                    email = st.text_input(
                        "Email address",
                        placeholder="Enter your email",
                        key="register_email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Minimum 8 characters",
                        key="register_password"
                    )

                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Re-enter your password",
                        key="register_confirm_password"
                    )

                    register_button = st.form_submit_button(
                        "Create Account",
                        width="stretch"
                    )

                if register_button:

                    if not all([
                        full_name.strip(),
                        username.strip(),
                        email.strip(),
                        password,
                        confirm_password
                    ]):

                        st.warning(
                            "Please complete all fields."
                        )

                    elif password != confirm_password:

                        st.error(
                            "Passwords do not match."
                        )

                    elif len(password) < 8:

                        st.error(
                            "Password must contain at least "
                            "8 characters."
                        )

                    else:

                        try:

                            with st.spinner(
                                "Creating your account..."
                            ):

                                response = sign_up(
                                    full_name,
                                    username,
                                    email,
                                    password
                                )

                            if response.session:

                                st.rerun()

                            else:

                                st.success(
                                    "If registration was successful, "
                                    "check your email for a "
                                    "verification link before signing in."
                                )

                                st.info(
                                    "After verifying your email, "
                                    "return to the Sign In tab. "
                                    "You can sign in using your "
                                    "email or username."
                                )

                        except ValueError as error:

                            st.error(str(error))

                        except Exception:

                            st.error(
                                "Unable to create account. "
                                "Please check your details "
                                "or try again later."
                            )

            # ==================================
            # AUTHENTICATION FOOTER
            # ==================================

            st.markdown(
                """
                <div class="auth-footer">
                    🔒 Powered by Supabase Authentication
                    <br><br>
                    AI Campus Copilot V2.0
                    <br>
                    Developed by Mahendra Mamillapalli
                </div>
                """,
                unsafe_allow_html=True
            )


# ==========================================
# PROTECT DASHBOARD
# ==========================================

def require_authentication():

    user = get_current_user()

    if user is None:

        render_auth_page()

        st.stop()

    return user


# ==========================================
# USER PROFILE SIDEBAR
# ==========================================

def render_user_sidebar(user):

    from html import escape

    metadata = user.user_metadata or {}

    full_name = metadata.get("full_name") or "Student"
    username = metadata.get("username") or ""
    email = user.email or ""

    initials = "".join(
        word[0].upper()
        for word in full_name.split()[:2]
    ) or "ST"

    full_name = escape(full_name)
    username = escape(username)
    email = escape(email)
    initials = escape(initials)

    st.markdown("""
    <style>

    .st-key-user_profile_card {
        background: linear-gradient(
            145deg, #151e30, #101827
        );
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        padding: 16px;
        margin-top: 12px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.2);
    }

    .profile-header {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .profile-avatar {
        width: 48px;
        height: 48px;
        flex-shrink: 0;
        border-radius: 50%;
        background: linear-gradient(
            135deg, #0891b2, #2563eb
        );
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        font-weight: 700;
        color: white;
        box-shadow: 0 0 15px rgba(37,99,235,0.25);
    }

    .profile-name {
        color: #f1f5f9;
        font-size: 14px;
        font-weight: 700;
        overflow-wrap: anywhere;
    }

    .profile-username {
        color: #94a3b8;
        font-size: 12px;
        margin-top: 3px;
    }

    .profile-status {
        color: #4ade80;
        font-size: 11px;
        margin-top: 5px;
    }

    .profile-email {
        color: #94a3b8;
        font-size: 12px;
        overflow-wrap: anywhere;
        border-top: 1px solid #293548;
        padding-top: 14px;
        margin-top: 15px;
    }

    .st-key-auth_logout button {
        background: rgba(239,68,68,0.08) !important;
        color: #f87171 !important;
        border: 1px solid rgba(239,68,68,0.35) !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        min-height: 42px;
        transition: all 0.3s ease;
    }

    .st-key-auth_logout button:hover {
        background: #dc2626 !important;
        color: white !important;
        border-color: #ef4444 !important;
        box-shadow: 0 0 15px rgba(239,68,68,0.3);
    }

    </style>
    """, unsafe_allow_html=True)

    with st.sidebar:

        st.divider()

        with st.container(key="user_profile_card"):

            st.markdown(
                f"""
                <div class="profile-header">
                    <div class="profile-avatar">{initials}</div>
                    <div>
                        <div class="profile-name">{full_name}</div>
                        <div class="profile-username">@{username}</div>
                        <div class="profile-status">● Active session</div>
                    </div>
                </div>
                <div class="profile-email">✉ {email}</div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "↪ Sign Out",
                key="auth_logout",
                width="stretch"
            ):
                sign_out()