import streamlit as st

def apply_custom_css():
    """Inject global CSS from style.css into the app."""
    try:
        with open("frontend/style.css") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("Custom style.css not found in frontend/")

def page_header(title: str, subtitle: str = "", icon: str = "📊"):
    """Top header on main page (app.py)."""
    st.markdown(
        f"""
        <div class="card" style="margin-bottom:1.5rem;">
            <div class="main-title">{icon} {title}</div>
            <div class="main-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def section_title(title: str, icon: str = "📁"):
    """Section title inside pages."""
    st.markdown(
        f"""<div class="sub-title">{icon} {title}</div>""",
        unsafe_allow_html=True,
    )

def stat_row(stats: list[dict]):
    """
    Render a row of metric cards.
    Each stat dict: {"label": str, "value": str|int|float, "hint": str}
    """
    cols = st.columns(len(stats))
    for col, stat in zip(cols, stats):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">{stat.get("label","").upper()}</div>
                    <div class="metric-value">{stat.get("value","")}</div>
                    <div class="metric-footer">{stat.get("hint","")}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

def soft_divider():
    st.markdown("<hr class='hr-soft' />", unsafe_allow_html=True)
