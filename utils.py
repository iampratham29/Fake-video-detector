import cv2
import numpy as np
import pywt
from skimage import exposure

def extract_frames(video_path, max_frames=400, step=5):
    cap = cv2.VideoCapture(video_path)
    frames = []
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret: break
        if idx % step == 0:
            frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if len(frames) >= max_frames:
                break
        idx += 1
    cap.release()
    return frames

# ---------------------------
# 1. Noise residual map
# ---------------------------
def compute_noise_residual(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    coeffs = pywt.wavedec2(gray, 'db1', level=2)
    coeffs_H = list(coeffs)
    coeffs_H[0] *= 0  # remove approximation to keep noise only
    noise_map = pywt.waverec2(coeffs_H, 'db1')
    return noise_map

def noise_consistency(frames):
    noise_vars = []
    for f in frames:
        nm = compute_noise_residual(f)
        noise_vars.append(np.var(nm))
    noise_vars = np.array(noise_vars)
    return np.var(noise_vars)  # temporal inconsistency

# ---------------------------
# 2. Temporal Flicker
# ---------------------------
def brightness_flicker(frames):
    br = []
    for f in frames:
        gray = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
        br.append(np.mean(gray))
    br = np.array(br)
    return np.var(np.diff(br))

# ---------------------------
# 3. Optical Flow Instability
# ---------------------------
def optical_flow_instability(frames):
    flows = []
    for i in range(len(frames)-1):
        f1 = cv2.cvtColor(frames[i], cv2.COLOR_RGB2GRAY)
        f2 = cv2.cvtColor(frames[i+1], cv2.COLOR_RGB2GRAY)
        flow = cv2.calcOpticalFlowFarneback(
            f1, f2, None,
            0.5, 3, 15, 3, 5, 1.2, 0
        )
        magnitude = np.sqrt(flow[...,0]**2 + flow[...,1]**2)
        flows.append(np.var(magnitude))
    flows = np.array(flows)
    return np.var(flows)

# ---------------------------
# 4. Sharpness Oscillation
# ---------------------------
def sharpness_oscillation(frames):
    sharpness = []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
        lap = cv2.Laplacian(g, cv2.CV_64F)
        sharpness.append(lap.var())
    sharpness = np.array(sharpness)
    return np.var(sharpness)

# ---------------------------
# 5. Boundary Artifacts
# ---------------------------
def boundary_artifacts(frames):
    vals = []
    for f in frames:
        edges = cv2.Canny(
            cv2.cvtColor(f, cv2.COLOR_RGB2GRAY),
            80, 150
        )
        vals.append(np.mean(edges))
    vals = np.array(vals)
    return np.var(vals)

# ---------------------------
# 6. Color Consistency
# ---------------------------
def color_consistency(frames):
    diffs = []
    for i in range(len(frames)-1):
        h1, _ = exposure.histogram(frames[i])
        h2, _ = exposure.histogram(frames[i+1])
        h1 = h1 / (np.sum(h1)+1e-6)
        h2 = h2 / (np.sum(h2)+1e-6)
        diffs.append(np.sum(np.abs(h1 - h2)))
    diffs = np.array(diffs)
    return np.var(diffs)

# ---------------------------
# Final VIDEX computation
# ---------------------------
def compute_videx(frames):
    noise_score = noise_consistency(frames)
    flicker_score = brightness_flicker(frames)
    flow_score = optical_flow_instability(frames)
    sharp_score = sharpness_oscillation(frames)
    boundary_score = boundary_artifacts(frames)
    color_score = color_consistency(frames)

    # normalize to 0–1
    def norm(x): return 1 - np.exp(-x/50)
    ns, fs, os, ss = map(norm, 
        [noise_score, flicker_score, flow_score, sharp_score]
    )
    bs = norm(boundary_score)
    cs = norm(color_score)

    videx = (
        0.18*ns + 0.18*fs + 0.18*os + 
        0.18*ss + 0.14*bs + 0.14*cs
    )

    return {
        "videx": float(videx),
        "noise": float(ns),
        "flicker": float(fs),
        "flow": float(os),
        "sharp": float(ss),
        "boundary": float(bs),
        "color": float(cs),
    }
