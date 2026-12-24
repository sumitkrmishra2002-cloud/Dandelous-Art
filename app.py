import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from PIL import Image
import streamlit as st

st.set_page_config(page_title="Dandelous-Art", page_icon="🎨", layout="wide")

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
ADMIN_ART_DIR = DATA_DIR / "admin_art"
REQ_ART_DIR = DATA_DIR / "requests_art"
DB_FILE = DATA_DIR / "store.json"

CATEGORIES = ["Family", "Bhagwan", "Anime", "Cinematic", "Ordered", "Other"]

for d in (ADMIN_ART_DIR, REQ_ART_DIR):
    d.mkdir(parents=True, exist_ok=True)


def load_store() -> dict:
    if DB_FILE.exists():
        return json.loads(DB_FILE.read_text(encoding="utf-8"))
    return {"admin_artworks": [], "public_requests": []}


def save_store(data: dict) -> None:
    DB_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def get_admin_password() -> str:
    if "ADMIN_PASSWORD" in st.secrets:
        return str(st.secrets["ADMIN_PASSWORD"])
    return os.getenv("ADMIN_PASSWORD", "dandelous-admin")


def save_uploaded_image(uploaded_file, target_dir: Path) -> str:
    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    filename = f"{uuid.uuid4().hex[:12]}{ext}"
    out_path = target_dir / filename
    img = Image.open(uploaded_file)
    if img.mode in ("RGBA", "P") and ext in {".jpg", ".jpeg"}:
        img = img.convert("RGB")
    img.thumbnail((1600, 1600))
    img.save(out_path, quality=88, optimize=True)
    return filename


if "is_admin" not in st.session_state:
    st.session_state.is_admin = False
if "active_view" not in st.session_state:
    st.session_state.active_view = "All Art"

store = load_store()

# --- FANCY GALLERY THEME ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(212, 168, 83, 0.14), transparent 38%),
            radial-gradient(circle at 88% 8%, rgba(168, 85, 247, 0.10), transparent 35%),
            #0d0e12;
        color: #f3f4f6;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3.5rem;
        max-width: 1280px;
    }
    #MainMenu, footer {visibility: hidden;}

    .hero-box {
        background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.015));
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 22px;
        padding: 1.8rem 2.1rem;
        margin-bottom: 1.25rem;
        backdrop-filter: blur(10px);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
    }
    .hero-title {
        font-family: 'Cormorant Garamond', serif;
        font-size: clamp(2.2rem, 4vw, 3.2rem);
        font-weight: 700;
        letter-spacing: 0.02em;
        line-height: 1.05;
        margin: 0;
        background: linear-gradient(90deg, #fff7e6 0%, #e5be73 55%, #ffffff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        color: #a1a1aa;
        font-size: 0.95rem;
        margin-top: 0.45rem;
    }
    .stats-row {
        display: flex;
        gap: 0.75rem;
        flex-wrap: wrap;
    }
    .stat-pill {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(229, 190, 115, 0.25);
        border-radius: 999px;
        padding: 0.45rem 0.95rem;
        font-size: 0.82rem;
        color: #f5d89b;
        font-weight: 600;
    }

    .art-card {
        background: #14161d;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 0.85rem;
        margin-bottom: 0.65rem;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    }
    .art-card:hover {
        transform: translateY(-4px);
        border-color: rgba(229, 190, 115, 0.45);
        box-shadow: 0 16px 34px rgba(0, 0, 0, 0.45);
    }
    .art-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #f9fafb;
        margin-top: 0.65rem;
    }
    .meta-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        margin-top: 0.55rem;
        flex-wrap: wrap;
    }
    .price-badge {
        background: linear-gradient(135deg, #e5be73, #b88732);
        color: #111;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
    }
    .status-badge {
        font-size: 0.75rem;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        border: 1px solid rgba(255,255,255,0.16);
        color: #d4d4d8;
        background: rgba(255,255,255,0.04);
    }
    .cat-tag {
        color: #a1a1aa;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 0.2rem;
    }

    div[data-testid="stImage"] img {
        border-radius: 13px;
        aspect-ratio: 4 / 5;
        object-fit: cover;
    }

    .stButton > button {
        border-radius: 12px !important;
        border: 1px solid rgba(255,255,255,0.14) !important;
        background: rgba(255,255,255,0.04) !important;
        color: #f3f4f6 !important;
        font-weight: 600 !important;
        transition: all 0.18s ease !important;
    }
    .stButton > button:hover {
        border-color: #e5be73 !important;
        color: #f5d89b !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- HERO HEADER ---
art_count = len(store["admin_artworks"])
req_count = len(store["public_requests"])
st.markdown(
    f"""
    <div class="hero-box">
        <div>
            <h1 class="hero-title">Dandelous-Art</h1>
            <div class="hero-sub">Curated originals • Custom commissions • Community art requests</div>
        </div>
        <div class="stats-row">
            <div class="stat-pill">✦ {art_count} Artworks</div>
            <div class="stat-pill">💬 {req_count} Requests</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR: ADMIN LOGIN ---
with st.sidebar:
    st.markdown("### Studio Access")
    if not st.session_state.is_admin:
        pwd = st.text_input("Admin Password", type="password")
        if st.button("Unlock Admin", use_container_width=True):
            if pwd == get_admin_password():
                st.session_state.is_admin = True
                st.session_state.active_view = "Admin Upload"
                st.rerun()
            else:
                st.error("Wrong password")
    else:
        st.success("Admin mode active")
        if st.button("Lock Admin", use_container_width=True):
            st.session_state.is_admin = False
            if st.session_state.active_view == "Admin Upload":
                st.session_state.active_view = "All Art"
            st.rerun()

    st.divider()
    st.caption("Tip: Free Streamlit hosting resets local uploads on restart unless wired to GitHub/DB.")

# --- NAVIGATION PILLS ---
nav_items = ["All Art", *CATEGORIES, "Public Requests"]
if st.session_state.is_admin:
    nav_items.append("Admin Upload")

nav_cols = st.columns(len(nav_items))
for col, label in zip(nav_cols, nav_items):
    is_active = st.session_state.active_view == label
    btn_type = "primary" if is_active else "secondary"
    with col:
        if st.button(label, key=f"nav_{label}", type=btn_type, use_container_width=True):
            st.session_state.active_view = label
            st.rerun()

st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)


def render_art_grid(items: list[dict], show_delete: bool = False):
    if not items:
        st.info("Is section me abhi koi artwork nahi hai.")
        return
    cols = st.columns(3)
    for idx, item in enumerate(items):
        with cols[idx % 3]:
            st.markdown('<div class="art-card">', unsafe_allow_html=True)
            img_path = ADMIN_ART_DIR / item["file"]
            if img_path.exists():
                st.image(str(img_path), use_container_width=True)
            else:
                st.warning("Image missing")

            price_str = f"₹{item['price']}" if item.get("price") not in (None, "") else "On Request"
            status_str = item.get("status", "Available")
            st.markdown(f'<div class="cat-tag">{item["category"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="art-title">{item["title"]}</div>', unsafe_allow_html=True)
            st.markdown(
                f"""
                <div class="meta-line">
                    <span class="price-badge">{price_str}</span>
                    <span class="status-badge">{status_str}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

            if item.get("notes"):
                with st.expander("Notes & Medium"):
                    st.write(item["notes"])
            if show_delete:
                if st.button("Delete Piece", key=f"del_{item['id']}", use_container_width=True):
                    store["admin_artworks"] = [x for x in store["admin_artworks"] if x["id"] != item["id"]]
                    if img_path.exists():
                        img_path.unlink(missing_ok=True)
                    save_store(store)
                    st.rerun()


view = st.session_state.active_view

if view == "All Art":
    q = st.text_input("Search artworks", placeholder="Search by title (e.g. Krishna, Family, Anime)")
    arts = list(reversed(store["admin_artworks"]))
    if q:
        arts = [a for a in arts if q.lower() in a["title"].lower()]
    render_art_grid(arts, show_delete=st.session_state.is_admin)

elif view in CATEGORIES:
    st.markdown(f"### {view} Collection")
    cat_arts = [a for a in reversed(store["admin_artworks"]) if a["category"] == view]
    render_art_grid(cat_arts, show_delete=st.session_state.is_admin)

elif view == "Public Requests":
    st.markdown("### Community Art Board")
    st.caption("Reference image daalo, idea share karo, ya kisi bhi request par comment karo.")

    with st.form("public_request_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Your Name", placeholder="Guest / Apna naam")
        title = c2.text_input("Request Title", placeholder="e.g. Couple portrait in anime style")
        notes = st.text_area("Style, Size, Budget Notes")
        ref_img = st.file_uploader("Reference Image (optional)", type=["jpg", "jpeg", "png", "webp"])
        submitted = st.form_submit_button("Post Request")
        if submitted:
            if not title.strip():
                st.error("Title likhna zaroori hai.")
            else:
                saved_img = save_uploaded_image(ref_img, REQ_ART_DIR) if ref_img else None
                store["public_requests"].append(
                    {
                        "id": uuid.uuid4().hex[:10],
                        "name": name.strip() or "Guest",
                        "title": title.strip(),
                        "notes": notes.strip(),
                        "file": saved_img,
                        "created_at": datetime.now().strftime("%d %b %Y, %H:%M"),
                        "comments": [],
                    }
                )
                save_store(store)
                st.success("Request live ho gayi!")
                st.rerun()

    st.divider()
    for req in reversed(store["public_requests"]):
        with st.container(border=True):
            c1, c2 = st.columns([1, 2.2])
            with c1:
                if req.get("file"):
                    p = REQ_ART_DIR / req["file"]
                    if p.exists():
                        st.image(str(p), use_container_width=True)
            with c2:
                st.markdown(f"#### {req['title']}")
                st.caption(f"Requested by **{req['name']}** • {req['created_at']}")
                if req.get("notes"):
                    st.write(req["notes"])

                st.markdown("**Comments**")
                for c in req.get("comments", []):
                    st.markdown(f"- **{c['author']}** · *{c['time']}* — {c['text']}")

                with st.form(f"comment_form_{req['id']}", clear_on_submit=True):
                    cc1, cc2, cc3 = st.columns([1.2, 3, 1])
                    author = cc1.text_input("Name", placeholder="Guest", key=f"auth_{req['id']}")
                    text = cc2.text_input("Comment", placeholder="Write feedback...", key=f"txt_{req['id']}")
                    if cc3.form_submit_button("Send"):
                        if text.strip():
                            req.setdefault("comments", []).append(
                                {
                                    "author": author.strip() or "Guest",
                                    "text": text.strip(),
                                    "time": datetime.now().strftime("%d %b %Y, %H:%M"),
                                }
                            )
                            save_store(store)
                            st.rerun()

elif view == "Admin Upload" and st.session_state.is_admin:
    st.markdown("### Admin Studio — Upload Artwork")
    with st.form("admin_upload_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        category = c1.selectbox("Category", CATEGORIES)
        price = c2.number_input("Price (₹)", min_value=0, step=100, value=0)
        status = c3.selectbox("Status", ["Available", "Sold", "Commissioned"])
        title = st.text_input("Artwork Title")
        notes = st.text_area("Notes / Medium / Dimensions")
        img = st.file_uploader("Artwork Image", type=["jpg", "jpeg", "png", "webp"])
        if st.form_submit_button("Publish Artwork"):
            if not title.strip() or img is None:
                st.error("Title aur image dono chahiye.")
            else:
                saved = save_uploaded_image(img, ADMIN_ART_DIR)
                store["admin_artworks"].append(
                    {
                        "id": uuid.uuid4().hex[:10],
                        "category": category,
                        "title": title.strip(),
                        "price": int(price) if price > 0 else None,
                        "status": status,
                        "notes": notes.strip(),
                        "file": saved,
                    }
                )
                save_store(store)
                st.success(f"{category} me publish ho gaya!")
                st.rerun()
