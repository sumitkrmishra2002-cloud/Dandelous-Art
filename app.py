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

store = load_store()

# --- TOP HEADER ---
st.markdown(
    """
    <div style="display:flex;align-items:baseline;justify-content:space-between;padding-bottom:0.5rem;border-bottom:1px solid #333;">
        <h1 style="margin:0;">Dandelous-Art</h1>
        <span style="color:#9aa0a6;font-size:0.95rem;">Admin Gallery • Price Tags • Public Requests</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR: ADMIN LOGIN ---
with st.sidebar:
    st.header("Admin Access")
    if not st.session_state.is_admin:
        pwd = st.text_input("Admin Password", type="password")
        if st.button("Unlock Admin", use_container_width=True):
            if pwd == get_admin_password():
                st.session_state.is_admin = True
                st.rerun()
            else:
                st.error("Wrong password")
    else:
        st.success("Admin unlocked")
        if st.button("Lock Admin", use_container_width=True):
            st.session_state.is_admin = False
            st.rerun()

    st.divider()
    st.caption("Note: Free Streamlit hosting resets local files on restart unless connected to GitHub API / DB.")

# --- NAVIGATION ---
tabs = st.tabs(["All Art", *CATEGORIES, "Public Requests"] + (["Admin Upload"] if st.session_state.is_admin else []))


def render_art_grid(items: list[dict], show_delete: bool = False):
    if not items:
        st.info("Is category me abhi koi artwork nahi hai.")
        return
    cols = st.columns(3)
    for idx, item in enumerate(items):
        with cols[idx % 3]:
            img_path = ADMIN_ART_DIR / item["file"]
            if img_path.exists():
                st.image(str(img_path), use_container_width=True)
            else:
                st.warning("Image missing")

            price_str = f"₹{item['price']}" if item.get("price") not in (None, "") else "Price on request"
            st.markdown(f"**{item['title']}** — `{price_str}`")
            st.caption(f"{item['category']} • {item.get('status', 'Available')}")
            if item.get("notes"):
                with st.expander("Details"):
                    st.write(item["notes"])
            if show_delete:
                if st.button("Delete", key=f"del_{item['id']}"):
                    store["admin_artworks"] = [x for x in store["admin_artworks"] if x["id"] != item["id"]]
                    if img_path.exists():
                        img_path.unlink(missing_ok=True)
                    save_store(store)
                    st.rerun()


# Tab 0: All Art
with tabs[0]:
    q = st.text_input("Search by title", placeholder="e.g. Krishna, Family, Portrait")
    arts = list(reversed(store["admin_artworks"]))
    if q:
        arts = [a for a in arts if q.lower() in a["title"].lower()]
    render_art_grid(arts, show_delete=st.session_state.is_admin)

# Tabs 1..6: Categories
for i, cat in enumerate(CATEGORIES, start=1):
    with tabs[i]:
        cat_arts = [a for a in reversed(store["admin_artworks"]) if a["category"] == cat]
        render_art_grid(cat_arts, show_delete=st.session_state.is_admin)

# Public Requests + Comments Tab
req_tab_idx = 1 + len(CATEGORIES)
with tabs[req_tab_idx]:
    st.subheader("Public Art Requests & Comments")
    st.write("Koi bhi apni reference art upload karke request daal sakta hai aur kisi bhi request par comment kar sakta hai.")

    with st.form("public_request_form", clear_on_submit=True):
        name = st.text_input("Your Name", placeholder="Anonymous ya apna naam")
        title = st.text_input("What do you want made?", placeholder="e.g. Couple sketch in anime style")
        notes = st.text_area("Details / Budget / Size")
        ref_img = st.file_uploader("Upload Reference Art (optional)", type=["jpg", "jpeg", "png", "webp"])
        submitted = st.form_submit_button("Submit Request")
        if submitted:
            if not title.strip():
                st.error("Request title likhna zaroori hai.")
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
                st.success("Request upload ho gayi!")
                st.rerun()

    st.divider()
    for req in reversed(store["public_requests"]):
        with st.container(border=True):
            c1, c2 = st.columns([1, 2])
            with c1:
                if req.get("file"):
                    p = REQ_ART_DIR / req["file"]
                    if p.exists():
                        st.image(str(p), use_container_width=True)
            with c2:
                st.markdown(f"**{req['title']}**")
                st.caption(f"By {req['name']} • {req['created_at']}")
                if req.get("notes"):
                    st.write(req["notes"])

                st.markdown("**Comments**")
                for c in req.get("comments", []):
                    st.markdown(f"- **{c['author']}** ({c['time']}): {c['text']}")

                with st.form(f"comment_form_{req['id']}", clear_on_submit=True):
                    cc1, cc2 = st.columns([1, 3])
                    author = cc1.text_input("Name", placeholder="Guest", key=f"auth_{req['id']}")
                    text = cc2.text_input("Add a comment", key=f"txt_{req['id']}")
                    if st.form_submit_button("Post Comment"):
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

# Admin Upload Tab (only visible when unlocked)
if st.session_state.is_admin:
    with tabs[-1]:
        st.subheader("Admin: Upload New Artwork")
        with st.form("admin_upload_form", clear_on_submit=True):
            category = st.selectbox("Category", CATEGORIES)
            title = st.text_input("Artwork Title")
            price = st.number_input("Price (₹)", min_value=0, step=100, value=0)
            status = st.selectbox("Status", ["Available", "Sold", "Commissioned"])
            notes = st.text_area("Notes / Medium / Dimensions")
            img = st.file_uploader("Artwork Image", type=["jpg", "jpeg", "png", "webp"])
            ok = st.form_submit_button("Publish Artwork")
            if ok:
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
                    st.success(f"{category} me upload ho gaya!")
                    st.rerun()
