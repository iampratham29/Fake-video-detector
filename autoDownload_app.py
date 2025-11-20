import streamlit as st
import yt_dlp
import tempfile
import os

from videx_utils_parallel import (
    extract_frames,
    compute_videx_parallel
)

st.title("VIDEX – Deepfake Detector for YouTube Videos (No Upload Needed)")

yt_url = st.text_input("Enter YouTube Video URL")

max_duration = st.slider("Analyze first X seconds", 5, 30, 12)

if st.button("Analyze YouTube Video"):
    if not yt_url:
        st.error("Please enter a YouTube link.")
        st.stop()

    st.info("Downloading video... (using robust download method)")

    # Create temporary MP4 file
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tmp_path = tmp_file.name
    tmp_file.close()

    # Robust download function with multiple strategies
    def download_video_robust(url, out_path):
        # Remove existing file to avoid caching issues
        if os.path.exists(out_path):
            os.remove(out_path)
        
        strategies = [
            {
                "name": "Default player client",
                "opts": {
                    "format": "best[height<=720]/best",
                    "outtmpl": out_path,
                    "extractor_args": {"youtube": {"player_client": ["default"]}},
                    "download_sections": f"*0-{max_duration}",
                    "quiet": False,
                }
            },
            {
                "name": "Android client", 
                "opts": {
                    "format": "best[height<=480]/best",
                    "outtmpl": out_path,
                    "extractor_args": {"youtube": {"player_client": ["android"]}},
                    "download_sections": f"*0-{max_duration}",
                    "quiet": False,
                }
            },
            {
                "name": "Web client MP4",
                "opts": {
                    "format": "18/best[ext=mp4]/best",
                    "outtmpl": out_path,
                    "extractor_args": {"youtube": {"player_client": ["web"]}},
                    "quiet": False,
                }
            },
            {
                "name": "Basic fallback",
                "opts": {
                    "format": "worst[height>=240]/worst",
                    "outtmpl": out_path,
                    "quiet": False,
                }
            }
        ]
        
        for strategy in strategies:
            try:
                st.write(f"🔄 Trying: {strategy['name']}")
                
                # Remove file before each attempt
                if os.path.exists(out_path):
                    os.remove(out_path)
                
                with yt_dlp.YoutubeDL(strategy["opts"]) as ydl:
                    ydl.download([url])
                
                # Check if download was successful
                if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
                    file_size = os.path.getsize(out_path)
                    st.success(f"✅ Success with {strategy['name']} - File size: {file_size:,} bytes")
                    return True
                else:
                    size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
                    st.warning(f"❌ {strategy['name']} failed - file size: {size} bytes")
                    
            except Exception as e:
                st.warning(f"❌ {strategy['name']} error: {str(e)}")
                continue
        
        return False

    try:
        success = download_video_robust(yt_url, tmp_path)
        if not success:
            st.error("❌ All download strategies failed! This video may not be accessible or may have restrictions.")
            st.stop()
    except Exception as e:
        st.error(f"Download error: {e}")
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        st.stop()

    st.success("✅ Download complete! Processing frames...")

    # Extract frames with multiple attempts
    frames = []
    extraction_attempts = [
        {"max_frames": 200, "step": 1},   # Most aggressive
        {"max_frames": 300, "step": 2},   # Medium
        {"max_frames": 400, "step": 3},   # Conservative
    ]
    
    for i, params in enumerate(extraction_attempts):
        st.write(f"🎬 Frame extraction attempt {i+1}: step={params['step']}, max_frames={params['max_frames']}")
        frames = extract_frames(tmp_path, **params)
        st.write(f"📊 Result: {len(frames)} frames extracted")
        
        if len(frames) >= 5:
            break
    
    if len(frames) < 5:
        st.error(f"❌ Could not extract enough frames. Got {len(frames)} frames (need at least 5).")
        st.error("This might be due to:")
        st.error("• Video format/encoding issues")
        st.error("• Corrupted download")
        st.error("• Very short video duration")
        os.remove(tmp_path)
        st.stop()

    st.success(f"✅ Successfully extracted {len(frames)} frames!")
    st.info("🧠 Running enhanced VIDEX analysis...")

    try:
        scores = compute_videx_parallel(frames)
        
        # Enhanced display with new scoring system
        st.subheader(f"🔥 VIDEX Score: {scores['videx']:.3f}")

        # Updated thresholds and confidence
        if scores["videx"] < 0.25:
            interpretation = "✅ Likely Real"
            confidence = "High" if scores["videx"] < 0.15 else "Medium"
            st.success(f"{interpretation} ({confidence} Confidence)")
        elif scores["videx"] < 0.5:
            interpretation = "⚠️ Uncertain"
            confidence = "Low"
            st.warning(f"{interpretation} ({confidence} Confidence)")
        else:
            interpretation = "🚨 Likely AI/Fake"
            confidence = "High" if scores["videx"] > 0.7 else "Medium"
            st.error(f"{interpretation} ({confidence} Confidence)")

        # Enhanced component analysis
        st.subheader("📊 Component Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Core AI Indicators:**")
            noise_indicator = "🔴 HIGH" if scores["noise"] > 0.8 else "🟡 MED" if scores["noise"] > 0.5 else "🟢 LOW"
            sharp_indicator = "🔴 HIGH" if scores["sharp"] > 0.8 else "🟡 MED" if scores["sharp"] > 0.5 else "🟢 LOW" 
            st.write(f"• Noise artifacts: {scores['noise']:.3f} {noise_indicator}")
            st.write(f"• Sharpness vars: {scores['sharp']:.3f} {sharp_indicator}")
            
        with col2:
            st.write("**Motion & Temporal:**")
            flow_indicator = "🔴 HIGH" if scores["flow"] > 0.6 else "🟡 MED" if scores["flow"] > 0.3 else "🟢 LOW"
            flicker_indicator = "🔴 HIGH" if scores["flicker"] > 0.5 else "🟡 MED" if scores["flicker"] > 0.3 else "🟢 LOW"
            st.write(f"• Motion flow: {scores['flow']:.3f} {flow_indicator}")
            st.write(f"• Brightness flicker: {scores['flicker']:.3f} {flicker_indicator}")

        # AI artifact detection
        if scores["noise"] > 0.8 or scores["sharp"] > 0.8:
            st.subheader("🤖 AI Artifacts Detected")
            if scores["noise"] > 0.8:
                st.write("⚠️ High frequency noise patterns (typical of AI generation)")
            if scores["sharp"] > 0.8:
                st.write("⚠️ Unnatural sharpness variations (AI processing artifacts)")
            if scores["flow"] > 0.6:
                st.write("⚠️ Inconsistent motion flow (temporal AI artifacts)")
            if scores["flicker"] > 0.5:
                st.write("⚠️ Brightness flickering (frame-by-frame AI inconsistencies)")

        # Raw scores for technical users
        with st.expander("🔧 Technical Details"):
            st.json(scores)
            st.write(f"**Frames analyzed:** {len(frames)}")
            st.write(f"**Analysis duration:** ~{max_duration} seconds")
            
    except Exception as e:
        st.error(f"❌ VIDEX analysis failed: {str(e)}")
        st.write("This might be due to insufficient frame data or processing errors.")
    
    finally:
        # Always clean up temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
            st.write("🧹 Temporary files cleaned up")
