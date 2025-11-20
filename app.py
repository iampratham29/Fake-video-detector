import streamlit as st
import tempfile
import numpy as np
import matplotlib.pyplot as plt

from utils import (
    extract_frames,
    compute_videx
)

st.title("VIDEX – General Deepfake Detector (No Face Required)")

video = st.file_uploader("Upload Video", type=["mp4","avi","mov"])
step = st.slider("Frame Step", 3, 15, 5)
max_frames = st.slider("Max Frames", 100, 500, 300)

if video and st.button("Analyze"):
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(video.read())
        path = f.name

    st.info("Extracting frames...")
    frames = extract_frames(path, max_frames=max_frames, step=step)
    st.write(f"Frames analyzed: {len(frames)}")

    st.info("Computing VIDEX score...")
    res = compute_videx(frames)

    st.subheader(f"VIDEX Score: {res['videx']:.3f}")

    if res['videx'] < 0.3:
        st.success("Likely Real (<0.3)")
    elif res['videx'] < 0.6:
        st.warning("Uncertain (0.3–0.6)")
    else:
        st.error("Likely Fake (>0.6)")

    st.json(res)
