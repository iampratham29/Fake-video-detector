import cv2
import numpy as np
import pywt
from skimage import exposure
from concurrent.futures import ProcessPoolExecutor

# ---------------------------------------------------------
# FRAME EXTRACTION
# ---------------------------------------------------------
def extract_frames(video_path, max_frames=400, step=5):
    cap = cv2.VideoCapture(video_path)
    
    # Check if video opened successfully
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return []
    
    # Get video properties for debugging
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    duration = frame_count / fps if fps > 0 else 0
    
    print(f"Video info - FPS: {fps}, Frames: {frame_count}, Duration: {duration:.2f}s")
    
    frames = []
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Check if frame is valid
        if frame is None or frame.size == 0:
            idx += 1
            continue
            
        if idx % step == 0:
            try:
                # Convert color space
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(rgb_frame)
                
                if len(frames) >= max_frames:
                    break
            except Exception as e:
                print(f"Error processing frame {idx}: {e}")
                
        idx += 1

    cap.release()
    print(f"Extracted {len(frames)} frames from {idx} total frames")
    return frames


# ---------------------------------------------------------
# PER-FRAME FUNCTIONS (Used in parallel)
# ---------------------------------------------------------
def compute_noise_var(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    coeffs = pywt.wavedec2(gray, 'db1', level=2)
    
    # keep only noise residual
    coeffs_H = list(coeffs)
    coeffs_H[0] *= 0
    noise_map = pywt.waverec2(coeffs_H, 'db1')
    
    return np.var(noise_map)


def compute_sharpness(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    return lap.var()


def compute_edges(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(g, 80, 150)
    return np.mean(edges)


def compute_brightness(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    return np.mean(g)


# ---------------------------------------------------------
# COLOR HISTOGRAM DIFF (just for pairs)
# ---------------------------------------------------------
def hist_diff(pair):
    f1, f2 = pair
    h1, _ = exposure.histogram(f1)
    h2, _ = exposure.histogram(f2)
    h1 = h1 / (np.sum(h1) + 1e-6)
    h2 = h2 / (np.sum(h2) + 1e-6)
    return np.sum(np.abs(h1 - h2))


# ---------------------------------------------------------
# OPTICAL FLOW (pairwise)
# ---------------------------------------------------------
def optical_flow_var(pair):
    f1, f2 = pair
    g1 = cv2.cvtColor(f1, cv2.COLOR_RGB2GRAY)
    g2 = cv2.cvtColor(f2, cv2.COLOR_RGB2GRAY)

    flow = cv2.calcOpticalFlowFarneback(
        g1, g2, None,
        0.5, 3, 15, 3, 5, 1.2, 0
    )
    magnitude = np.sqrt(flow[...,0]**2 + flow[...,1]**2)
    return np.var(magnitude)


# ---------------------------------------------------------
# PARALLEL VIDEX COMPUTATION
# ---------------------------------------------------------
def compute_videx_parallel(frames):

    with ProcessPoolExecutor() as exe:
        
        # 1. NOISE
        noise_vars = list(exe.map(compute_noise_var, frames))
        noise_score = np.var(noise_vars)

        # 2. BRIGHTNESS FLICKER
        br_vals = list(exe.map(compute_brightness, frames))
        flicker_score = np.var(np.diff(br_vals))

        # 3. SHARPNESS
        sharp_vals = list(exe.map(compute_sharpness, frames))
        sharp_score = np.var(sharp_vals)

        # 4. BOUNDARY ARTIFACTS
        edge_vals = list(exe.map(compute_edges, frames))
        boundary_score = np.var(edge_vals)

        # Pairs for optical flow + color hist diff
        paired = [(frames[i], frames[i+1]) for i in range(len(frames)-1)]

        # 5. OPTICAL FLOW
        flow_vals = list(exe.map(optical_flow_var, paired))
        flow_score = np.var(flow_vals)

        # 6. COLOR CONSISTENCY
        color_vals = list(exe.map(hist_diff, paired))
        color_score = np.var(color_vals)

    # Improved normalization for AI detection
    # Higher sensitivity to noise and sharpness artifacts (key AI indicators)
    def norm_sensitive(x, scale=30): return 1 - np.exp(-x / scale)
    def norm_regular(x, scale=50): return 1 - np.exp(-x / scale)
    
    # Apply more sensitive normalization to AI-critical features
    ns = norm_sensitive(noise_score, 25)      # More sensitive to noise artifacts
    ss = norm_sensitive(sharp_score, 35)      # More sensitive to sharpness inconsistencies
    fs = norm_regular(flicker_score, 40)      # Standard sensitivity
    os = norm_regular(flow_score, 45)         # Standard sensitivity  
    bs = norm_regular(boundary_score, 50)     # Standard sensitivity
    cs = norm_regular(color_score, 50)        # Standard sensitivity

    # Reweighted for better AI detection (emphasize noise and sharpness)
    videx = 0.30*ns + 0.25*ss + 0.15*fs + 0.12*os + 0.10*bs + 0.08*cs

    return {
        "videx": float(videx),
        "noise": float(ns),
        "flicker": float(fs),
        "flow": float(os),
        "sharp": float(ss),
        "boundary": float(bs),
        "color": float(cs),
    }
