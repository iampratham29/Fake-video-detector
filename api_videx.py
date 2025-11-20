from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import tempfile
import os

from videx_utils_parallel import extract_frames, compute_videx_parallel


# ------------------------------
# Simple robust download function
# ------------------------------
def download_video_robust(url, out_path):
    """Try multiple download strategies until one works"""
    
    # Remove existing file to avoid caching issues
    if os.path.exists(out_path):
        os.remove(out_path)
    
    strategies = [
        # Strategy 1: Use default player client (avoids JS runtime issues)
        {
            "name": "Default player client",
            "opts": {
                "format": "best[height<=720]/best",
                "outtmpl": out_path,
                "extractor_args": {"youtube": {"player_client": ["default"]}},
                "no_warnings": False,
                "quiet": False,
            }
        },
        # Strategy 2: Use android client (often works for shorts)
        {
            "name": "Android client", 
            "opts": {
                "format": "best[height<=720]/best",
                "outtmpl": out_path,
                "extractor_args": {"youtube": {"player_client": ["android"]}},
                "no_warnings": False,
                "quiet": False,
            }
        },
        # Strategy 3: Use web client with specific format
        {
            "name": "Web client MP4",
            "opts": {
                "format": "18/best[ext=mp4]/best",
                "outtmpl": out_path,
                "extractor_args": {"youtube": {"player_client": ["web"]}},
                "no_warnings": False,
                "quiet": False,
            }
        },
        # Strategy 4: Basic best without client specification
        {
            "name": "Basic fallback",
            "opts": {
                "format": "worst[height>=240]/worst",
                "outtmpl": out_path,
                "no_warnings": False,
                "quiet": False,
            }
        }
    ]
    
    for strategy in strategies:
        try:
            print(f"Trying strategy: {strategy['name']}")
            
            # Remove file before each attempt
            if os.path.exists(out_path):
                os.remove(out_path)
            
            with yt_dlp.YoutubeDL(strategy["opts"]) as ydl:
                ydl.download([url])
            
            # Check if download was successful
            if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
                file_size = os.path.getsize(out_path)
                print(f"Success with strategy: {strategy['name']} - File size: {file_size} bytes")
                return True
            else:
                size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
                print(f"Strategy {strategy['name']} failed - file size: {size} bytes")
                
        except Exception as e:
            print(f"Strategy {strategy['name']} failed: {e}")
            continue
    
    return False


# ------------------------------
# YouTube Shorts optimized download
# ------------------------------
def download_shorts(url, out_path):
    """Optimized download for YouTube Shorts"""
    opts = {
        # Try multiple format options for better compatibility
        "format": "(best[height<=1080]/best)[protocol^=http]",
        "merge_output_format": "mp4",
        "outtmpl": out_path,
        
        # Shorts-specific optimizations
        "writesubtitles": False,
        "writeautomaticsub": False,
        "no_warnings": False,  # Enable warnings for debugging
        "ignoreerrors": False,
        
        # Additional options to handle difficult videos
        "extract_flat": False,
        "force_json": False,
        "simulate": False,
        
        "quiet": False,  # Enable output for debugging
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        # First, get info to check if video is available
        info = ydl.extract_info(url, download=False)
        if not info:
            raise Exception("Could not extract video information")
            
        print(f"Video title: {info.get('title', 'Unknown')}")
        print(f"Duration: {info.get('duration', 'Unknown')} seconds")
        print(f"Available formats: {len(info.get('formats', []))}")
        
        # Now download
        ydl.download([url])


# ------------------------------
# Request Model
# ------------------------------
class AnalyzeRequest(BaseModel):
    url: str
    max_duration: int = 12


# ------------------------------
# FastAPI App
# ------------------------------
app = FastAPI(title="VIDEX - Deepfake API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------
# Partial Download (Safe)
# ------------------------------
def download_first_seconds(url, out_path, max_duration):
    opts = {
        # More compatible format selection
        "format": "best[protocol^=http][height<=720]/best[protocol^=http]/best",

        "merge_output_format": "mp4",
        "outtmpl": out_path,

        # partial download using sections (Python API supported)
        "download_sections": f"*0-{max_duration}",

        # prevent single-frame DASH issues
        "hls_prefer_native": True,
        "http_chunk_size": 1048576,

        # Additional options for better compatibility
        "writesubtitles": False,
        "writeautomaticsub": False,
        "ignoreerrors": False,
        "extract_flat": False,

        "quiet": False,  # Enable for debugging
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        # Get info first
        info = ydl.extract_info(url, download=False)
        print(f"Partial download - Video duration: {info.get('duration', 'Unknown')}s")
        ydl.download([url])


# ------------------------------
# Full Download Fallback
# ------------------------------
def download_full(url, out_path):
    opts = {
        # Try the most compatible format first
        "format": "best[protocol^=http]/best",
        "merge_output_format": "mp4",
        "outtmpl": out_path,
        
        # Additional options for better success rate
        "writesubtitles": False,
        "writeautomaticsub": False,
        "ignoreerrors": False,
        "extract_flat": False,
        
        "quiet": False,  # Enable for debugging
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        # Get info first to validate
        info = ydl.extract_info(url, download=False)
        print(f"Full download - Video info: {info.get('title', 'Unknown')} ({info.get('duration', 'Unknown')}s)")
        ydl.download([url])


# ------------------------------
# Endpoint
# ------------------------------
@app.get("/")
async def root():
    return {"message": "VIDEX API is running", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0"}

@app.post("/analyze_yt")
async def analyze_yt(req: AnalyzeRequest):

    yt_url = req.url
    max_duration = req.max_duration

    # create temporary file
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tmp_path = tmp_file.name
    tmp_file.close()

    # ------------------------------
    # ROBUST DOWNLOAD (TRY MULTIPLE STRATEGIES)
    # ------------------------------
    try:
        print(f"Attempting robust download for: {yt_url}")
        
        success = download_video_robust(yt_url, tmp_path)
        
        if not success:
            raise Exception("All download strategies failed")
            
        file_size = os.path.getsize(tmp_path)
        print(f"Downloaded file size: {file_size} bytes")
        
        if file_size < 1000:
            raise Exception("Downloaded file too small")
            
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")

    # ------------------------------
    # FRAME EXTRACTION WITH MULTIPLE ATTEMPTS
    # ------------------------------
    print("Attempting frame extraction...")
    frames = []
    
    # Try different extraction parameters
    extraction_attempts = [
        {"max_frames": 200, "step": 1},   # Most aggressive
        {"max_frames": 300, "step": 2},   # Medium
        {"max_frames": 400, "step": 3},   # Conservative
    ]
    
    for i, params in enumerate(extraction_attempts):
        print(f"Extraction attempt {i+1}: step={params['step']}, max_frames={params['max_frames']}")
        frames = extract_frames(tmp_path, **params)
        print(f"  Result: {len(frames)} frames")
        
        if len(frames) >= 5:
            print(f"Success! Got {len(frames)} frames")
            break
    
    # Final check
    if len(frames) < 5:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        
        file_size = os.path.getsize(tmp_path) if os.path.exists(tmp_path) else 0
        raise HTTPException(
            status_code=400, 
            detail=f"Could not extract enough frames. Got {len(frames)} frames (need at least 5). Video file size: {file_size} bytes. This might be due to video format, encoding issues, or the video being too short."
        )

    # ------------------------------
    # PROCESS VIDEO
    # ------------------------------
    try:
        scores = compute_videx_parallel(frames)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"VIDEX processing error: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # Enhanced interpretation with better thresholds for AI detection
    videx = scores["videx"]
    
    # Adjusted thresholds - more sensitive to AI artifacts
    if videx < 0.25:
        interpretation = "likely_real"
        confidence = "High" if videx < 0.15 else "Medium"
    elif videx < 0.5:
        interpretation = "uncertain" 
        confidence = "Low"
    else:
        interpretation = "likely_fake"
        confidence = "High" if videx > 0.7 else "Medium"
    
    # Detailed analysis for better understanding
    analysis_details = {
        "ai_indicators": {
            "high_noise_artifacts": scores["noise"] > 0.8,
            "unnatural_sharpness": scores["sharp"] > 0.8, 
            "motion_inconsistencies": scores["flow"] > 0.6,
            "temporal_flicker": scores["flicker"] > 0.5
        },
        "dominant_artifacts": []
    }
    
    # Identify dominant artifacts
    if scores["noise"] > 0.8:
        analysis_details["dominant_artifacts"].append("High frequency noise patterns (typical of AI generation)")
    if scores["sharp"] > 0.8:
        analysis_details["dominant_artifacts"].append("Unnatural sharpness variations (AI processing artifacts)")
    if scores["flow"] > 0.6:
        analysis_details["dominant_artifacts"].append("Inconsistent motion flow (temporal AI artifacts)")
    if scores["flicker"] > 0.5:
        analysis_details["dominant_artifacts"].append("Brightness flickering (frame-by-frame AI inconsistencies)")

    return {
        "videx": videx,
        "interpretation": interpretation,
        "confidence": confidence,
        "frames_analyzed": len(frames),
        "component_scores": {
            "noise": scores["noise"],
            "flicker": scores["flicker"], 
            "flow": scores["flow"],
            "sharp": scores["sharp"],
            "boundary": scores["boundary"],
            "color": scores["color"]
        },
        "analysis": analysis_details,
        # Legacy format for backward compatibility
        "noise": scores["noise"],
        "flicker": scores["flicker"],
        "flow": scores["flow"],
        "sharp": scores["sharp"], 
        "boundary": scores["boundary"],
        "color": scores["color"]
    }
