"""Login master para el dashboard interno — Francisca y Nora.

Nora tiene acceso restringido: solo el panel de Seguimiento Reuniones.
Francisca tiene acceso completo (sin restricción de páginas).
"""
from __future__ import annotations
import sys, base64, inspect
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

sys.path.insert(0, str(ROOT))
from shared.config import master_passwords

SESSION_KEY = "master_logged_in"
USER_KEY = "master_user"

_DISPLAY_NAMES = {
    "francisca": "Francisca Polanco",
    "nora": "Nora",
    "mary": "Mari",
}

# Usuarios con acceso restringido -> conjunto de páginas que sí pueden abrir.
# La clave de cada página es el `stem` del archivo en dashboard/pages/
# (nombre sin extensión), p. ej. "1_Seguimiento_Reuniones".
_RESTRICTED_PAGES = {
    "nora": {"1_Seguimiento_Reuniones"},
    "mary": {"1_Seguimiento_Reuniones"},
}
# Página a la que se redirige a un usuario restringido si intenta abrir otra.
_HOME_PAGE_FOR_RESTRICTED = "pages/1_Seguimiento_Reuniones.py"


def _img_b64(fname: str, h: int = 56) -> str:
    p = ASSETS_DIR / fname
    if not p.exists():
        return ""
    ext = p.suffix.lstrip(".")
    d = base64.b64encode(p.read_bytes()).decode()
    return f'<img src="data:image/{ext};base64,{d}" height="{h}" style="object-fit:contain;vertical-align:middle">'


def _check(user: str, pwd: str) -> bool:
    passwords = master_passwords()
    expected = passwords.get(user.lower().strip(), "")
    return bool(expected) and pwd == expected


def get_current_user() -> str:
    """Devuelve el nombre visible del usuario logueado, o cadena vacía."""
    return _DISPLAY_NAMES.get(st.session_state.get(USER_KEY, ""), "")


def get_allowed_pages() -> set[str] | None:
    """Páginas permitidas para el usuario actual.

    Devuelve None si el usuario no tiene restricción (acceso completo),
    o un conjunto de `stem`s de páginas permitidas si está restringido.
    """
    return _RESTRICTED_PAGES.get(st.session_state.get(USER_KEY, ""))


def _hide_nonallowed_nav(allowed: set[str]) -> None:
    """Oculta del menú lateral todas las páginas que no estén permitidas.

    Streamlit lista automáticamente todas las páginas de `pages/`. Para un
    usuario restringido dejamos visible solo el link permitido usando el
    fragmento del nombre en el href (Streamlit deriva la URL del nombre de
    archivo sin el prefijo numérico).
    """
    shows = ""
    for stem in allowed:
        # "1_Seguimiento_Reuniones" -> "Seguimiento_Reuniones"
        url_part = stem.split("_", 1)[-1] if stem[:1].isdigit() else stem
        shows += (
            f'[data-testid="stSidebarNav"] ul li:has(a[href*="{url_part}"])'
            "{display:list-item !important;}\n"
        )
    st.markdown(
        "<style>"
        '[data-testid="stSidebarNav"] ul li{display:none !important;}\n'
        f"{shows}"
        "</style>",
        unsafe_allow_html=True,
    )


def logout() -> None:
    st.session_state[SESSION_KEY] = False
    st.session_state[USER_KEY] = ""
    st.session_state["admin_mode"] = False
    st.rerun()


def _show_login_page() -> None:
    """Muestra la pantalla de login master a pantalla completa."""
    st.markdown("""
    <style>
    .stApp {
        background: #333333 !important;
    }
    [data-testid="stAppViewContainer"] > .main {
        background: #333333 !important;
        min-height: 100vh;
    }
    [data-testid="stHeader"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    .block-container { padding-top: 0 !important; }
    footer { display: none !important; }
    #MainMenu{ display: none !important; }
    div[data-testid="stForm"] {
        background: #FAFAF8 !important;
        border: 1px solid #D8D8D5 !important;
        border-radius: 16px !important;
        padding: 28px 28px 22px !important;
        box-shadow: 0 18px 50px rgba(0,0,0,.18);
    }
    div[data-testid="stTextInput"] label { display: none !important; }
    div[data-testid="stTextInput"] input {
        background: #FFFFFF !important;
        border: 1px solid #EDECEA !important;
        color: #1A1A1A !important;
    }
    </style>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        logo = _img_b64("cp_mark_dark.png", 54)
        logo_div = '<div style="margin-bottom:14px">' + logo + '</div>' if logo else ""
        st.markdown(
            f'<div style="text-align:center;padding:72px 0 28px">'
            f'{logo_div}'
            f'<div style="color:#FFD700;font-size:14px;font-weight:700">'
            f'Plataforma operativa interna</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        with st.form("master_login_form", clear_on_submit=False):
            user = st.text_input(
                "Usuario", placeholder="Usuario",
                label_visibility="collapsed", key="ml_user",
            )
            pwd = st.text_input(
                "Contraseña", type="password", placeholder="••••••••",
                label_visibility="collapsed", key="ml_pwd",
            )
            st.markdown('<div style="margin-top:8px"></div>', unsafe_allow_html=True)
            submitted = st.form_submit_button("Ingresar ", use_container_width=True, type="primary")

            if submitted:
                if _check(user, pwd):
                    st.session_state[SESSION_KEY] = True
                    st.session_state[USER_KEY] = user.lower().strip()
                    st.session_state["admin_mode"] = True
                    st.rerun()
                else:
                    st.markdown(
                        '<div style="background:#fef2f2;border:1px solid #fca5a5;border-radius:8px;'
                        'padding:10px 14px;color:#991b1b;font-weight:600;margin-top:10px;text-align:center">'
                        'Usuario o contraseña incorrectos</div>',
                        unsafe_allow_html=True,
                    )

        st.markdown(
            '<div style="text-align:center;color:#475569;font-size:12px;margin-top:20px">'
            'Solo para uso interno del equipo Conprospección</div>',
            unsafe_allow_html=True,
        )


def require_master_auth() -> bool:
    """
    Llama esto al inicio de cada página interna.
    - Si ya está logueado: retorna True y setea admin_mode.
    - Si no: muestra el login y retorna False (la página debe hacer st.stop() después).
    """
    if st.session_state.get(SESSION_KEY):
        st.session_state["admin_mode"] = True
        # Ocultar el menú automático de páginas en TODAS las páginas internas.
        # La navegación se hace por las tarjetas del inicio y el botón "Volver".
        st.markdown(
            '<style>[data-testid="stSidebarNav"]{display:none !important;}</style>',
            unsafe_allow_html=True,
        )
        allowed = get_allowed_pages()
        if allowed is not None:
            # Usuario restringido: ocultar el resto del menú y bloquear el
            # acceso directo (por URL) a páginas no permitidas.
            _hide_nonallowed_nav(allowed)
            caller = Path(inspect.stack()[1].filename).stem
            if caller not in allowed:
                st.switch_page(_HOME_PAGE_FOR_RESTRICTED)
                st.stop()
        return True
    _show_login_page()
    return False


def render_master_user_sidebar() -> None:
    """Muestra el logo Conprospección, el usuario logueado y el logout."""
    nombre = get_current_user()
    if not nombre:
        return
    with st.sidebar:
        logo = _img_b64("cp_mark_dark.png", 40)
        if logo:
            st.markdown(
                f'<div style="text-align:center;padding:8px 0 4px">{logo}</div>',
                unsafe_allow_html=True,
            )
        st.markdown("---")
        st.markdown(
            f'<div style="padding:4px 0 10px;font-size:12px;color:#9a9a96">'
            f'Sesión de <b style="color:#f4f4f2">{nombre}</b></div>',
            unsafe_allow_html=True,
        )
        # Botones "Volver" y "Cerrar sesión" siempre visibles (dorado sobre carbón).
        st.markdown(
            """
            <style>
              [class*="st-key-master_logout"] button,
              [class*="st-key-master_home"] button {
                background: transparent !important;
                border: 1px solid #FFD700 !important;
                color: #FFD700 !important;
                font-weight: 700 !important;
              }
              [class*="st-key-master_logout"] button:hover,
              [class*="st-key-master_home"] button:hover {
                background: #FFD700 !important;
                color: #1A1A1A !important;
                border-color: #FFD700 !important;
              }
              [class*="st-key-master_logout"] button p,
              [class*="st-key-master_home"] button p { color: inherit !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )
        # "Volver al inicio" solo para acceso completo (los restringidos ya
        # quedan anclados a su única página permitida).
        if get_allowed_pages() is None:
            if st.button("← Volver al inicio", use_container_width=True, key="master_home"):
                st.switch_page("app.py")
        if st.button("Cerrar sesión", use_container_width=True, key="master_logout"):
            logout()
