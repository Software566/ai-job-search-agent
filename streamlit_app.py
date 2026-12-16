import html
import os
from typing import Any
from urllib.parse import urlparse

import requests
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def _get_api_base_url() -> str:
    api_base_url = os.getenv("JOB_SEARCH_API_URL")
    if api_base_url is None:
        try:
            api_base_url = st.secrets["JOB_SEARCH_API_URL"]
        except (KeyError, StreamlitSecretNotFoundError):
            api_base_url = "http://127.0.0.1:8000"

    api_base_url = api_base_url.strip()
    if not api_base_url:
        raise ValueError("JOB_SEARCH_API_URL must not be empty")
    return api_base_url.rstrip("/")


API_BASE_URL = _get_api_base_url()

st.set_page_config(
    page_title="Career Compass | AI Job Search",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #18332f;
        --muted: #6b7f78;
        --paper: #f5f6ef;
        --line: #e3e9e1;
        --teal: #0b7769;
        --teal-light: #e5f3ec;
        --amber: #e7bd72;
        --lime: #d9ed9c;
    }

    html { font-size: 17px; }
    html, body, [class*="css"] {
        font-family: 'Inter', 'Segoe UI', sans-serif;
        color: var(--ink);
    }
    .stApp {
        background:
            radial-gradient(ellipse at 82% 2%, rgba(205, 225, 200, .3), transparent 28%),
            var(--paper);
    }
    [data-testid="stHeader"] { background: var(--paper); }
    [data-testid="stHeader"] button {
        color: var(--ink) !important;
        opacity: 1 !important;
    }
    [data-testid="stHeader"] svg { fill: var(--ink); }
    [data-testid="stHeader"] button[aria-label*="sidebar"] {
        border: 1px solid var(--line);
        border-radius: 10px;
        background: white;
    }
    [data-testid="stSidebar"] {
        background: #12342f;
        border-right: 0;
    }
    [data-testid="stSidebar"] * { color: #eef6f7; }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section {
        background: rgba(255,255,255,.07);
        border: 1px dashed rgba(255,255,255,.3);
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] small,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] span {
        color: #d3e2e7;
    }
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea {
        background: rgba(255,255,255,.08);
        color: white;
    }
    [data-testid="stSidebar"] input::placeholder { color: #b6c8ce; }
    [data-testid="stSidebar"] [data-testid="stSlider"] p { color: #d3e2e7; }
    [data-testid="stSidebar"] .stButton button {
        color: #17352f;
        background: var(--lime);
        border: 0;
        font-weight: 700;
        min-height: 2.8rem;
        box-shadow: 0 7px 18px rgba(8, 24, 21, .18);
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: #e7f5bd;
        color: #17352f;
        border: 0;
        transform: translateY(-1px);
    }
    .block-container { max-width: 1280px; padding-top: 2.4rem; padding-bottom: 4.2rem; }
    h1, h2, h3 { font-family: 'Inter', 'Segoe UI', sans-serif; color: var(--ink); }
    .site-nav {
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:1rem;
        margin:.1rem 0 1.5rem;
    }
    .site-nav .brand-lockup { margin:0; }
    .site-nav .brand-icon { color:white; background:#174c42; }
    .site-nav .brand-name { color:var(--ink); }
    .site-nav .brand-caption { color:#73857c; }
    .site-nav-right { display:flex; align-items:center; gap:1rem; }
    .status-pill {
        display:inline-flex;
        align-items:center;
        gap:.48rem;
        padding:.48rem .72rem;
        border:1px solid var(--line);
        border-radius:100px;
        color:#61756c;
        background:rgba(255,255,255,.62);
        font-size:.72rem;
        font-weight:700;
    }
    .status-pill:before {
        content:"";
        width:.42rem;
        height:.42rem;
        border-radius:50%;
        background:#31a87a;
        box-shadow:0 0 0 3px rgba(49,168,122,.12);
    }
    .status-pill.offline:before { background:#d68b55; box-shadow:0 0 0 3px rgba(214,139,85,.12); }
    .nav-cta {
        display:inline-flex;
        align-items:center;
        gap:.45rem;
        padding:.65rem .95rem;
        border-radius:10px;
        color:white !important;
        background:#174c42;
        font-size:.78rem;
        font-weight:750;
        text-decoration:none !important;
        transition:background .16s ease, transform .16s ease;
    }
    .nav-cta:hover { color:white !important; background:#0b7769; transform:translateY(-1px); }
    .search-anchor { height:0; }
    .st-key-search-panel {
        border:1px solid #e1e8df !important;
        border-radius:22px !important;
        background:rgba(255,255,255,.94);
        box-shadow:0 15px 40px rgba(39,66,50,.065);
        padding:1.5rem 1.7rem 1.35rem;
    }
    .search-heading {
        display:flex;
        align-items:flex-start;
        justify-content:space-between;
        gap:1rem;
        margin:.05rem 0 1rem;
    }
    .search-heading h2 {
        color:var(--ink);
        font-size:1.22rem;
        letter-spacing:-.04em;
        margin:0;
    }
    .search-heading p { color:var(--muted); font-size:.82rem; margin:.25rem 0 0; }
    .search-step {
        color:#7c9085;
        font-size:.67rem;
        font-weight:750;
        letter-spacing:.1em;
        white-space:nowrap;
    }
    [data-testid="stFileUploader"] section {
        min-height:6rem;
        border:1px dashed #b9cbbd;
        border-radius:13px;
        background:#f7faf6;
    }
    .stFormSubmitButton button {
        min-height:3rem;
        border:0;
        color:white;
        background:#174c42;
        font-weight:750;
        box-shadow:0 8px 18px rgba(23,76,66,.15);
        transition:background .16s ease, transform .16s ease;
    }
    .stFormSubmitButton button:hover {
        border:0;
        color:white;
        background:#0b7769;
        transform:translateY(-1px);
    }
    .how-section { margin:3rem 0 2.4rem; }
    .how-heading {
        display:flex;
        align-items:flex-end;
        justify-content:space-between;
        gap:1.5rem;
        margin-bottom:1.2rem;
    }
    .how-kicker {
        color:var(--teal);
        font-size:.67rem;
        font-weight:800;
        letter-spacing:.14em;
        text-transform:uppercase;
        margin-bottom:.45rem;
    }
    .how-heading h2 {
        color:var(--ink);
        font-size:1.75rem;
        letter-spacing:-.055em;
        line-height:1.15;
        margin:0;
    }
    .how-heading p {
        max-width:350px;
        color:var(--muted);
        font-size:.87rem;
        line-height:1.6;
        margin:0;
    }
    .feature-grid {
        display:grid;
        grid-template-columns:repeat(3,minmax(0,1fr));
        gap:1rem;
    }
    .feature-card {
        min-height:195px;
        padding:1.45rem 1.5rem;
        border:1px solid var(--line);
        border-radius:17px;
        background:rgba(255,255,255,.72);
        transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
    }
    .feature-card:hover {
        transform:translateY(-3px);
        border-color:#cbd9ce;
        box-shadow:0 12px 28px rgba(39,66,50,.07);
    }
    .feature-number {
        display:inline-grid;
        place-items:center;
        width:2rem;
        height:2rem;
        border-radius:10px;
        color:var(--teal);
        background:var(--teal-light);
        font-size:.7rem;
        font-weight:800;
    }
    .feature-card h3 {
        color:var(--ink);
        font-size:1rem;
        letter-spacing:-.025em;
        margin:1rem 0 .4rem;
    }
    .feature-card p { color:var(--muted); font-size:.82rem; line-height:1.6; margin:0; }
    .site-footer {
        display:flex;
        align-items:flex-start;
        justify-content:space-between;
        gap:1.5rem;
        padding:1.1rem 0 0;
        border-top:1px solid #e2e8e0;
        color:#7b8981;
        font-size:.72rem;
        line-height:1.55;
    }
    .site-footer strong { color:#52685f; }
    .brand-lockup {
        display: flex;
        align-items: center;
        gap: .75rem;
        margin: .25rem 0 1.8rem;
    }
    .brand-icon {
        display: grid;
        place-items: center;
        width: 2.5rem;
        height: 2.5rem;
        color: #183b35;
        background: var(--lime);
        border-radius: 12px;
        font-size: 1.2rem;
        font-weight: 800;
    }
    .brand-name {
        color: #f5f8f2;
        font-size: 1.03rem;
        font-weight: 750;
        letter-spacing: -.02em;
    }
    .brand-caption {
        color: #a9c5b9;
        font-size: .59rem;
        font-weight: 700;
        letter-spacing: .13em;
        margin-top: .13rem;
    }
    .hero {
        position: relative;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 2rem;
        min-height: 335px;
        padding: 3rem 3.5rem;
        border: 1px solid rgba(255,255,255,.13);
        border-radius: 28px;
        color: white;
        background: linear-gradient(118deg, #153b36 0%, #126e61 100%);
        box-shadow: 0 24px 60px rgba(30, 67, 55, .16);
        margin-bottom: 1.8rem;
    }
    .hero:after {
        content: "";
        position: absolute;
        width: 340px;
        height: 340px;
        right: 12%;
        top: -210px;
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 50%;
        box-shadow: 0 0 0 38px rgba(255,255,255,.035), 0 0 0 76px rgba(255,255,255,.022);
        pointer-events: none;
    }
    .hero-copy { position: relative; z-index: 1; max-width: 660px; }
    .hero-kicker {
        display: inline-flex;
        align-items: center;
        gap: .55rem;
        color: #c9e6d4;
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin-bottom: .9rem;
    }
    .hero-kicker:before {
        content: "";
        width: .45rem;
        height: .45rem;
        background: var(--lime);
        border-radius: 50%;
        box-shadow: 0 0 0 4px rgba(217,237,156,.12);
    }
    .hero h1 {
        color: white;
        font-size: clamp(2.4rem, 4.2vw, 3.7rem);
        letter-spacing: -.06em;
        line-height: 1.12;
        max-width: 650px;
        margin: 0;
    }
    .hero h1 em { color: var(--lime); font-style: normal; }
    .hero p {
        color: #d2e4dd;
        font-size: 1.07rem;
        line-height: 1.65;
        max-width: 560px;
        margin: 1rem 0 0;
    }
    .hero-art {
        position: relative;
        z-index: 1;
        flex: 0 0 265px;
        min-height: 205px;
        display: grid;
        place-items: center;
    }
    .orbit {
        position: absolute;
        width: 190px;
        height: 190px;
        border: 1px solid rgba(219,241,222,.23);
        border-radius: 50%;
        box-shadow: 0 0 0 22px rgba(255,255,255,.025), 0 0 0 46px rgba(255,255,255,.02);
    }
    .orbit:before, .orbit:after {
        content: "";
        position: absolute;
        border: 1px solid rgba(219,241,222,.18);
        border-radius: 50%;
    }
    .orbit:before { inset: 20px; }
    .orbit:after { inset: 43px; }
    .orbit-star {
        position: absolute;
        top: 21px;
        right: 13px;
        color: var(--lime);
        font-size: 1.25rem;
    }
    .signal-card {
        position: relative;
        width: 232px;
        padding: 1rem 1.05rem;
        border: 1px solid rgba(255,255,255,.25);
        border-radius: 17px;
        background: rgba(245,250,242,.12);
        box-shadow: 0 15px 40px rgba(10,31,26,.2);
        backdrop-filter: blur(14px);
    }
    .signal-label {
        color: #b8d7ca;
        font-size: .62rem;
        font-weight: 750;
        letter-spacing: .13em;
        text-transform: uppercase;
    }
    .signal-title {
        color: white;
        font-size: .96rem;
        font-weight: 700;
        margin: .35rem 0 .8rem;
    }
    .signal-flow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: .35rem;
    }
    .signal-step {
        color: #e7f2e9;
        font-size: .65rem;
        font-weight: 650;
        padding: .38rem .48rem;
        border: 1px solid rgba(255,255,255,.17);
        border-radius: 7px;
        background: rgba(255,255,255,.07);
    }
    .signal-arrow { color: var(--lime); font-size: .8rem; }
    .signal-caption {
        color: #bad1c7;
        font-size: .7rem;
        margin-top: .75rem;
    }
    .section-heading {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 1rem;
        margin: 2.1rem 0 1rem;
    }
    .section-heading h2 {
        font-size: 1.38rem;
        letter-spacing: -.04em;
        margin: 0;
    }
    .section-heading span { color: var(--muted); font-size: .88rem; }
    .result-card {
        background: rgba(255,255,255,.9);
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 1.35rem 1.5rem 1.15rem;
        margin: .8rem 0 1rem;
        box-shadow: 0 7px 24px rgba(31, 58, 49, .045);
        transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
    }
    .result-card:hover {
        transform: translateY(-2px);
        border-color: #c6d9cd;
        box-shadow: 0 15px 34px rgba(31, 58, 49, .09);
    }
    .job-head { display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; }
    .job-ident { display:flex; align-items:center; gap:.85rem; min-width:0; }
    .job-rank {
        display:grid;
        place-items:center;
        flex:0 0 2.45rem;
        height:2.45rem;
        border-radius:12px;
        color:var(--teal);
        background:var(--teal-light);
        font-size:.75rem;
        font-weight:800;
    }
    .job-title {
        font-family: 'Inter', 'Segoe UI', sans-serif;
        font-size: 1.12rem;
        font-weight: 750;
        letter-spacing: -.035em;
        color: var(--ink);
        margin: 0 0 .25rem;
    }
    .job-meta { color: var(--muted); font-size: .9rem; }
    .score-badge {
        display:flex;
        align-items:baseline;
        gap:.22rem;
        padding:.42rem .68rem;
        border:1px solid #d5e9dd;
        border-radius:11px;
        color:var(--teal);
        background:#eff7ef;
        white-space:nowrap;
    }
    .score-badge strong { font-size:1.2rem; line-height:1; }
    .score-badge span { color:#71877c; font-size:.68rem; font-weight:700; }
    .score-track {
        height:4px;
        margin:.95rem 0 .85rem;
        border-radius:99px;
        overflow:hidden;
        background:#e9efea;
    }
    .score-track span {
        display:block;
        height:100%;
        border-radius:inherit;
        background:linear-gradient(90deg, #4aab86, #0b7769);
    }
    .job-description {
        color: #4f6574;
        font-size: .93rem;
        line-height: 1.65;
        margin: .7rem 0 .9rem;
    }
    .skill-group { margin:.6rem 0; }
    .skill-label {
        display:block;
        color:#72857c;
        font-size:.66rem;
        font-weight:750;
        letter-spacing:.1em;
        margin-bottom:.22rem;
        text-transform:uppercase;
    }
    .chip {
        display: inline-block;
        border-radius: 100px;
        padding: .32rem .68rem;
        margin: .15rem .2rem .15rem 0;
        font-size: .76rem;
        font-weight: 600;
    }
    .chip-match { color: #087366; background: #e3f4ef; }
    .chip-missing { color: #876322; background: #fbf1dc; }
    .job-footer {
        display:flex;
        justify-content:flex-end;
        margin-top:.85rem;
        padding-top:.8rem;
        border-top:1px solid #edf1ec;
    }
    .apply-link {
        display:inline-flex;
        align-items:center;
        gap:.4rem;
        color:var(--teal);
        font-size:.82rem;
        font-weight:750;
        text-decoration:none;
    }
    .apply-link:hover { color:#09584f; text-decoration:underline; }
    .summary-card {
        background: rgba(255,255,255,.88);
        border: 1px solid var(--line);
        border-radius: 17px;
        padding: 1.05rem 1.2rem;
        min-height: 105px;
        box-shadow:0 6px 20px rgba(31,58,49,.035);
    }
    .summary-label {
        color: var(--muted);
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .07em;
        text-transform: uppercase;
    }
    .summary-value {
        color: var(--ink);
        font-family: 'Inter', 'Segoe UI', sans-serif;
        font-size: 1.7rem;
        font-weight: 800;
        margin-top: .2rem;
    }
    .empty-note {
        color:#78887f;
        font-size:.77rem;
        margin:1rem .2rem 0;
    }
    .no-results {
        padding:1.75rem;
        border:1px solid var(--line);
        border-radius:18px;
        color:var(--muted);
        background:rgba(255,255,255,.82);
        text-align:center;
    }
    .no-results strong {
        display:block;
        color:var(--ink);
        font-size:1.05rem;
        margin-bottom:.3rem;
    }
    [data-testid="stMetric"] {
        background: rgba(255,255,255,.9);
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: .85rem 1rem;
        box-shadow:0 6px 20px rgba(31,58,49,.035);
    }
    .stButton button, .stLinkButton a {
        border-radius: 11px;
        font-weight: 700;
    }
    @media (max-width: 700px) {
        .hero { padding: 2rem 1.6rem; border-radius: 20px; min-height:0; }
        .hero-art { display:none; }
        .section-heading { align-items:flex-start; flex-direction:column; gap:.35rem; }
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .site-nav-right { gap:.45rem; }
        .status-pill { font-size:.62rem; }
        .nav-cta { padding:.58rem .7rem; font-size:.7rem; }
        .st-key-search-panel { padding:1rem; }
        .how-heading { align-items:flex-start; flex-direction:column; gap:.55rem; }
        .feature-grid { grid-template-columns:1fr; }
        .feature-card { min-height:0; }
        .site-footer { flex-direction:column; gap:.4rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=30, show_spinner=False)
def check_api_health(api_base_url: str) -> tuple[bool, str]:
    try:
        response = requests.get(f"{api_base_url}/health", timeout=3)
        response.raise_for_status()
        return True, "Connected to the job search engine"
    except requests.RequestException:
        return False, "API is offline. Start it with `uvicorn app.main:app --reload`."


def safe_text(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


def render_chips(values: list[Any], style: str) -> str:
    if not values:
        return ""
    return "".join(
        f'<span class="chip {style}">{safe_text(value)}</span>'
        for value in values
    )


def render_job(job: dict[str, Any], index: int) -> None:
    score = max(0.0, min(100.0, float(job.get("match_score", 0) or 0)))
    title = safe_text(job.get("title") or "Untitled role")
    company = safe_text(job.get("company") or "Company not listed")
    location = safe_text(job.get("location") or "Location not listed")
    description = safe_text(job.get("description") or "No description provided.")
    matched = render_chips(job.get("matched_skills") or [], "chip-match")
    missing = render_chips(job.get("missing_skills") or [], "chip-missing")
    matched_group = (
        f'<div class="skill-group"><span class="skill-label">Your strengths</span>{matched}</div>'
        if matched
        else ""
    )
    missing_group = (
        f'<div class="skill-group"><span class="skill-label">Skills to grow</span>{missing}</div>'
        if missing
        else ""
    )

    job_url = str(job.get("url") or "").strip()
    parsed_url = urlparse(job_url)
    apply_link = ""
    if parsed_url.scheme in {"http", "https"} and parsed_url.netloc:
        apply_link = (
            '<div class="job-footer">'
            f'<a class="apply-link" href="{safe_text(job_url)}" target="_blank" '
            f'rel="noopener noreferrer">Explore role <span aria-hidden="true">↗</span></a>'
            "</div>"
        )

    st.markdown(
        f"""
        <article class="result-card">
          <div class="job-head">
            <div class="job-ident">
              <span class="job-rank">{index:02d}</span>
              <div>
                <div class="job-title">{title}</div>
                <div class="job-meta">{company} &nbsp;·&nbsp; {location}</div>
              </div>
            </div>
            <div class="score-badge"><strong>{score:.0f}%</strong><span>match</span></div>
          </div>
          <div class="score-track"><span style="width:{score:.1f}%"></span></div>
          <div class="job-description">{description}</div>
          {matched_group}
          {missing_group}
          {apply_link}
        </article>
        """,
        unsafe_allow_html=True,
    )


def render_marketing_sections() -> None:
    st.markdown(
        """
        <section class="how-section">
          <div class="how-heading">
            <div>
              <div class="how-kicker">A smarter starting point</div>
              <h2>More clarity at every step.</h2>
            </div>
            <p>A useful job search should show more than a list. Career Compass connects your experience to opportunities—and makes the reasoning easy to see.</p>
          </div>
          <div class="feature-grid">
            <article class="feature-card">
              <span class="feature-number">01</span>
              <h3>Built around your experience</h3>
              <p>Surface roles using the skills and context already present in your resume.</p>
            </article>
            <article class="feature-card">
              <span class="feature-number">02</span>
              <h3>Clear about the fit</h3>
              <p>Review matched strengths, missing skills, and the score behind each result.</p>
            </article>
            <article class="feature-card">
              <span class="feature-number">03</span>
              <h3>Useful for your next move</h3>
              <p>Compare a focused set of roles and decide which opportunities are worth pursuing.</p>
            </article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_site_footer() -> None:
    st.markdown(
        """
        <footer class="site-footer">
          <span><strong>Thoughtful matches, not automatic decisions.</strong> Review each listing before applying.</span>
          <span>Resume content is sent to the configured search API. Listings depend on the connected provider; demo roles may appear when none is configured.</span>
        </footer>
        """,
        unsafe_allow_html=True,
    )


def render_results(result: dict[str, Any]) -> None:
    jobs = result.get("jobs") or []
    role = result.get("role") or "your next role"
    skills = result.get("candidate_skills") or []
    location = result.get("location") or "Anywhere"

    st.markdown(
        f'<div class="section-heading"><h2>Your tailored shortlist</h2>'
        f'<span>{len(jobs)} roles · {safe_text(role)} · {safe_text(location)}</span></div>',
        unsafe_allow_html=True,
    )

    summary_columns = st.columns(3)
    summary_items = [
        ("Roles ranked", str(len(jobs))),
        ("Skills detected", str(len(skills))),
        ("Search location", str(location)),
    ]
    for column, (label, value) in zip(summary_columns, summary_items):
        column.markdown(
            f'<div class="summary-card"><div class="summary-label">{safe_text(label)}</div>'
            f'<div class="summary-value">{safe_text(value)}</div></div>',
            unsafe_allow_html=True,
        )

    if skills:
        st.markdown("**Skills found in your resume**")
        st.markdown(render_chips(skills, "chip-match"), unsafe_allow_html=True)

    evaluation = result.get("evaluation") or {}
    metric_names = [
        ("precision_at_k", "Precision"),
        ("recall_at_k", "Recall"),
        ("f1_at_k", "F1 score"),
        ("mrr_at_k", "MRR"),
        ("ndcg_at_k", "NDCG"),
    ]
    if evaluation.get("status") in {"estimated", "labeled"}:
        st.markdown(
            '<div class="section-heading"><h2>Search quality snapshot</h2>'
            '<span>Ranking metrics at the top results</span></div>',
            unsafe_allow_html=True,
        )
        metric_columns = st.columns(len(metric_names))
        for column, (key, label) in zip(metric_columns, metric_names):
            value = evaluation.get(key)
            column.metric(label, f"{float(value):.0%}" if value is not None else "—")
        if evaluation.get("status") == "estimated":
            st.caption("Estimated from role matching; these are indicative, not human-reviewed relevance labels.")

    if not jobs:
        st.markdown(
            '<div class="no-results"><strong>No matching roles found yet</strong>'
            'Try a broader role or a different location.</div>',
            unsafe_allow_html=True,
        )
        return

    for index, job in enumerate(jobs, start=1):
        render_job(job, index)


def main() -> None:
    api_is_healthy, _ = check_api_health(API_BASE_URL)
    status_text = "Search ready" if api_is_healthy else "Search service offline"
    status_class = "online" if api_is_healthy else "offline"

    st.markdown(
        f"""
        <nav class="site-nav">
          <div class="brand-lockup">
            <div class="brand-icon">✳</div>
            <div>
              <div class="brand-name">Career Compass</div>
              <div class="brand-caption">YOUR NEXT MOVE, MADE CLEAR</div>
            </div>
          </div>
          <div class="site-nav-right">
            <span class="status-pill {status_class}">{status_text}</span>
            <a class="nav-cta" href="#search">Find your match <span aria-hidden="true">↘</span></a>
          </div>
        </nav>
        <section class="hero">
          <div class="hero-copy">
            <div class="hero-kicker">AI-powered career matching</div>
            <h1>Find the work that <em>fits your next move.</em></h1>
            <p>Less scrolling. More direction. Turn your experience into a focused shortlist and see the strengths behind every opportunity.</p>
          </div>
          <div class="hero-art" aria-hidden="true">
            <div class="orbit"><span class="orbit-star">✦</span></div>
            <div class="signal-card">
              <div class="signal-label">The matching process</div>
              <div class="signal-title">Your experience, made searchable</div>
              <div class="signal-flow">
                <span class="signal-step">Resume</span>
                <span class="signal-arrow">→</span>
                <span class="signal-step">Skills</span>
                <span class="signal-arrow">→</span>
                <span class="signal-step">Roles</span>
              </div>
              <div class="signal-caption">Personalized matches, ranked for you</div>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div id="search" class="search-anchor"></div>', unsafe_allow_html=True)
    with st.container(border=True, key="search-panel"):
        st.markdown(
            """
            <div class="search-heading">
              <div>
                <div class="how-kicker">Start with your resume</div>
                <h2>Find roles that fit your next move.</h2>
                <p>Upload a PDF and choose what you’re looking for. We’ll take it from there.</p>
              </div>
              <div class="search-step">PDF UPLOAD&nbsp; · &nbsp;STEP 01</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("job-search-form", border=False):
            resume_column, role_column, location_column = st.columns(
                [1.25, 1, 1],
                gap="large",
            )
            with resume_column:
                resume = st.file_uploader(
                    "Resume (PDF)",
                    type=["pdf"],
                    max_upload_size=10,
                )
            with role_column:
                role = st.text_input("Role or job title", placeholder="e.g. Data analyst")
            with location_column:
                location = st.text_input("Preferred location", value="Remote")

            limit_column, button_column = st.columns([1, 1])
            with limit_column:
                limit = st.slider("Number of roles", min_value=1, max_value=20, value=10)
            with button_column:
                st.markdown('<div style="height:1.75rem"></div>', unsafe_allow_html=True)
                submitted = st.form_submit_button(
                    "✨  Find my matches",
                    use_container_width=True,
                )

        st.markdown(
            '<div class="empty-note">PDF only · Up to 10 MB · Your resume is sent to the configured search API to generate matches.</div>',
            unsafe_allow_html=True,
        )

        if submitted:
            if resume is None:
                st.error("Upload a PDF resume to search for matching roles.")
            else:
                with st.spinner("Reading your resume and ranking roles…"):
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/jobs/search",
                            data={
                                "role": role.strip(),
                                "location": location.strip() or "Remote",
                                "limit": limit,
                            },
                            files={
                                "resume": (
                                    resume.name,
                                    resume.getvalue(),
                                    "application/pdf",
                                )
                            },
                            timeout=(10, 300),
                        )
                        response.raise_for_status()
                        st.session_state["search_result"] = response.json()
                    except requests.Timeout:
                        st.error("The search took too long. Please try again; the first search may need extra time to load the matching model.")
                    except requests.HTTPError as error:
                        detail = "The search service returned an error."
                        try:
                            detail = error.response.json().get("detail", detail)
                        except (AttributeError, ValueError):
                            pass
                        st.error(f"Search failed: {detail}")
                    except requests.RequestException as error:
                        st.error(f"Could not reach the search service: {error}")
                    except ValueError:
                        st.error("The search service returned an invalid response.")

    if "search_result" in st.session_state:
        render_results(st.session_state["search_result"])
    else:
        render_marketing_sections()
    render_site_footer()


if __name__ == "__main__":
    main()
