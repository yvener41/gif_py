import streamlit as st
from PIL import Image
import io
import math

st.set_page_config(page_title="GIF Maker", page_icon="🎞️", layout="centered")

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    body { background-color: #1e1e2e; }
    .stApp { background-color: #1e1e2e; }
    h1 { color: #c4b5fd; }
    .stButton>button {
        background-color: #7c3aed;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: bold;
    }
    .stButton>button:hover { background-color: #6d28d9; color: white; }
    .block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)

st.title("🎞️ GIF Maker")
st.caption("Upload one or more images to create an animated GIF — then download it instantly.")

# ── Upload ────────────────────────────────────────────────────────────────────
uploaded_files = st.file_uploader(
    "Upload images (PNG, JPG, BMP, WEBP)",
    type=["png", "jpg", "jpeg", "bmp", "webp", "tiff"],
    accept_multiple_files=True,
)

# ── Settings ──────────────────────────────────────────────────────────────────
st.markdown("### ⚙️ Settings")

col1, col2 = st.columns(2)
with col1:
    delay = st.slider("Frame delay (ms)", min_value=50, max_value=2000, value=200, step=50)
    loop = st.number_input("Loop count (0 = infinite)", min_value=0, max_value=100, value=0)

with col2:
    size_option = st.selectbox(
        "Output size",
        ["Original", "320×240", "480×360", "640×480", "800×600"]
    )
    effect = st.selectbox(
        "Single-image effect",
        ["Zoom In", "Zoom Out", "Bounce", "Fade In", "Slide Right", "Rotate"],
        help="Only used when you upload exactly one image."
    )

# ── Helpers ───────────────────────────────────────────────────────────────────
def parse_size(opt):
    if opt == "Original":
        return None
    w, h = opt.replace("×", "x").split("x")
    return int(w), int(h)


def load_image(file, size):
    img = Image.open(file).convert("RGBA")
    if size:
        img = img.resize(size, Image.LANCZOS)
    return img


def normalize_size(frames):
    w, h = frames[0].size
    return [f.resize((w, h), Image.LANCZOS) for f in frames]


def apply_effect(img, effect_name, frame_count=12):
    frames = []
    w, h = img.size
    for i in range(frame_count):
        t = i / (frame_count - 1)

        if effect_name == "Zoom In":
            scale = 1.0 + 0.3 * t
            nw, nh = int(w * scale), int(h * scale)
            frame = img.resize((nw, nh), Image.LANCZOS)
            left, top = (nw - w) // 2, (nh - h) // 2
            frame = frame.crop((left, top, left + w, top + h))

        elif effect_name == "Zoom Out":
            scale = 1.3 - 0.3 * t
            nw, nh = int(w * scale), int(h * scale)
            frame = img.resize((nw, nh), Image.LANCZOS)
            left, top = (nw - w) // 2, (nh - h) // 2
            frame = frame.crop((left, top, left + w, top + h))

        elif effect_name == "Bounce":
            offset = int(20 * abs(math.sin(t * math.pi * 2)))
            frame = Image.new("RGBA", (w, h), (30, 30, 46, 255))
            frame.paste(img, (0, -offset), img)

        elif effect_name == "Fade In":
            frame = img.copy()
            alpha = frame.split()[3].point(lambda p: int(p * t))
            frame.putalpha(alpha)
            bg = Image.new("RGBA", (w, h), (30, 30, 46, 255))
            bg.paste(frame, mask=frame)
            frame = bg

        elif effect_name == "Slide Right":
            offset = int(w * (1 - t))
            frame = Image.new("RGBA", (w, h), (30, 30, 46, 255))
            frame.paste(img, (-offset, 0), img)

        elif effect_name == "Rotate":
            frame = img.rotate(-360 * t, expand=False, resample=Image.BICUBIC)

        else:
            frame = img.copy()

        frames.append(frame.convert("RGB"))
    return frames


# ── Preview uploaded images ───────────────────────────────────────────────────
if uploaded_files:
    st.markdown("### 🖼️ Uploaded Images")
    cols = st.columns(min(len(uploaded_files), 5))
    for i, f in enumerate(uploaded_files):
        with cols[i % 5]:
            st.image(f, caption=f.name, use_container_width=True)

# ── Generate ──────────────────────────────────────────────────────────────────
if uploaded_files:
    if st.button("✨ Generate GIF"):
        with st.spinner("Generating your GIF..."):
            try:
                size = parse_size(size_option)

                if len(uploaded_files) == 1:
                    img = load_image(uploaded_files[0], size)
                    frames = apply_effect(img, effect)
                else:
                    frames = [load_image(f, size).convert("RGB") for f in uploaded_files]
                    frames = normalize_size(frames)

                buf = io.BytesIO()
                frames[0].save(
                    buf,
                    format="GIF",
                    save_all=True,
                    append_images=frames[1:],
                    duration=delay,
                    loop=int(loop),
                    optimize=True,
                )
                buf.seek(0)

                st.success("GIF created!")
                st.image(buf, caption="Preview")

                buf.seek(0)
                st.download_button(
                    label="⬇️ Download GIF",
                    data=buf,
                    file_name="output.gif",
                    mime="image/gif",
                )

            except Exception as e:
                st.error(f"Error generating GIF: {e}")
else:
    st.info("Upload at least one image above to get started.")
