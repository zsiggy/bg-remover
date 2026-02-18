import streamlit as st
from PIL import Image
import numpy as np
import io

st.set_page_config(page_title="White BG Remover", page_icon="🧼", layout="centered")

st.title("🧼 Remove White Background ")
st.write("Upload plot images with white backgrounds and download transparent PNGs.")

def remove_white_background(pil_img: Image.Image, threshold: int = 15, feather: int = 0) -> Image.Image:
    img = pil_img.convert("RGBA")
    arr = np.array(img).astype(np.int16)

    rgb = arr[..., :3]
    # 0 means pure white; bigger means farther from white
    dist = np.max(255 - rgb, axis=-1)

    alpha = arr[..., 3].copy()

    # Remove near-white background
    bg = dist <= threshold
    alpha[bg] = 0

    # Optional feathering to soften edges
    if feather > 0:
        ramp = (dist - threshold) / max(1, feather)
        ramp = np.clip(ramp, 0, 1)
        alpha = (alpha.astype(np.float32) * ramp).astype(np.uint8)

    arr[..., 3] = alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    return out

def pil_to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

with st.sidebar:
    st.header("Settings")
    threshold = st.slider("Near-white threshold", 0, 80, 15,
                          help="Higher removes more near-white pixels (risk: removing light gridlines).")
    feather = st.slider("Edge feather", 0, 10, 2,
                        help="Softens edges a bit. Try 0–3 for plots.")
    st.caption("Tip: If gridlines disappear, lower threshold. If you see a halo, raise it slightly.")

uploaded = st.file_uploader(
    "Upload one or more images",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True
)

if not uploaded:
    st.info("Upload images to begin.")
    st.stop()

for file in uploaded:
    col1, col2 = st.columns(2, gap="large")

    img = Image.open(file)
    out = remove_white_background(img, threshold=threshold, feather=feather)

    with col1:
        st.subheader("Original")
        st.image(img, use_container_width=True)

    with col2:
        st.subheader("Transparent PNG")
        st.image(out, use_container_width=True)

        out_bytes = pil_to_png_bytes(out)
        base_name = file.name.rsplit(".", 1)[0]
        st.download_button(
            label="Download PNG",
            data=out_bytes,
            file_name=f"{base_name}_transparent.png",
            mime="image/png"
        )

st.success("Done! Adjust sliders if needed and download your PNGs.")
