# VIDEX – General Deepfake Detector

A comprehensive deepfake detection system with **three different modes** of operation. VIDEX analyzes video frames without requiring facial recognition, making it suitable for detecting various types of AI-generated and manipulated content.

## 🎯 **Three Operation Modes**

### 1. **📁 Manual Upload Mode** - Traditional file upload
### 2. **🔗 YouTube Analysis Mode** - Direct YouTube URL analysis  
### 3. **🌐 Browser Extension Mode** - Real-time browser analysis

## ✨ **Features**

- **🎭 No Face Required**: Works on any video content, not just faces
- **🤖 AI Detection**: Specifically tuned to detect AI-generated content (Sora, Runway, etc.)
- **⚡ Real-time Analysis**: Multiple analysis methods for different use cases
- **📊 Detailed Scoring**: Component-wise analysis with confidence levels
- **🎨 Visual Indicators**: Color-coded results and artifact detection
- **🔧 Customizable**: Adjustable parameters for different scenarios

## How It Works

The VIDEX algorithm analyzes video frames using:
- Wavelet-based noise residual analysis
- Statistical feature extraction from frame sequences
- Advanced signal processing techniques to detect manipulation artifacts
- Machine learning patterns to identify synthetic content

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone or download the repository**
   ```bash
   git clone <repository-url>
   cd "Fake-video detector"
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv myenv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   myenv\Scripts\activate
   ```
   
   On macOS/Linux:
   ```bash
   source myenv/bin/activate
   ```

4. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 **Usage Instructions**

### **Mode 1: 📁 Manual Upload (Traditional)**

**For analyzing locally downloaded videos**

1. **Start the manual upload interface**:
   ```bash
   streamlit run app.py
   ```
   
2. **Access the application**:
   - Opens automatically at `http://localhost:8501`
   - Upload your video file (MP4, AVI, MOV supported)

3. **Configure parameters**:
   - **Frame Step**: 3-15 (lower = more accurate, slower)
   - **Max Frames**: 100-500 (higher = more thorough)

4. **Analyze and get results**:
   - **< 0.25**: ✅ Likely Real 
   - **0.25 - 0.5**: ⚠️ Uncertain
   - **> 0.5**: 🚨 Likely AI/Fake

---

### **Mode 2: 🔗 YouTube Analysis (Enhanced)**

**For analyzing YouTube videos directly via URL**

1. **Start the YouTube analysis interface**:
   ```bash
   .\run_enhanced_app.bat
   ```
   *OR manually:*
   ```bash
   streamlit run autoDownload_app.py
   ```

2. **Analyze YouTube videos**:
   - Paste any YouTube URL (regular videos or Shorts)
   - Set analysis duration (5-30 seconds)
   - Automatic robust download with multiple strategies
   - Enhanced AI detection with artifact analysis

3. **Features**:
   - ✅ **Robust Download**: Multiple fallback strategies for difficult videos
   - ✅ **Smart Frame Extraction**: Automatic retry with different parameters
   - ✅ **Enhanced AI Detection**: Improved scoring for AI-generated content
   - ✅ **Detailed Analysis**: Component breakdown with visual indicators

---

### **Mode 3: 🌐 Browser Extension (Real-time)**

**For real-time analysis while browsing social media**

#### **Installation:**

1. **Start the API server**:
   ```bash
   .\start_api_fixed.bat
   ```
   *OR manually:*
   ```bash
   uvicorn api_videx:app --host 0.0.0.0 --port 8001 --reload
   ```

2. **Install Chrome Extension**:
   - Open Chrome and go to `chrome://extensions/`
   - Enable "Developer mode" (top-right toggle)
   - Click "Load unpacked"
   - Select the `chrome_extension_videx` folder
   - Pin the VIDEX extension to your toolbar

#### **Usage:**

1. **Navigate to supported platforms**:
   - YouTube (videos and Shorts)
   - TikTok, Instagram, Twitter/X, Facebook
   
2. **Analyze videos**:
   - Click the VIDEX extension icon
   - Click "Analyze Video" when on a video page
   - Get real-time results with confidence indicators

3. **Features**:
   - ✅ **Instant Analysis**: No need to download videos
   - ✅ **Platform Integration**: Works across multiple social media sites
   - ✅ **Confidence Scoring**: High/Medium/Low confidence levels
   - ✅ **AI Artifact Detection**: Specific indicators for different AI generation methods

## Technical Details

### Algorithm Components

- **Frame Extraction**: Samples video frames at specified intervals
- **Noise Residual Analysis**: Uses wavelet decomposition to extract manipulation artifacts
- **Statistical Features**: Computes various statistical measures across frame sequences
- **VIDEX Scoring**: Combines multiple detection metrics into a unified score

### Performance Considerations

- **Processing Time**: Depends on video length and analysis parameters
- **Memory Usage**: Scales with number of frames and video resolution
- **Accuracy**: Higher with more frames but requires more computational resources

## 📁 **Project Structure**

```
Fake-video detector/
├── 📱 MANUAL UPLOAD MODE
│   ├── app.py                    # Traditional upload interface
│   └── utils.py                  # Basic detection utilities
│
├── 🔗 YOUTUBE ANALYSIS MODE  
│   ├── autoDownload_app.py       # Enhanced YouTube analysis
│   ├── videx_utils_parallel.py   # Advanced VIDEX algorithms
│   └── run_enhanced_app.bat      # Easy startup script
│
├── 🌐 BROWSER EXTENSION MODE
│   ├── api_videx.py              # FastAPI backend server
│   ├── start_api_fixed.bat       # API server startup
│   └── chrome_extension_videx/   # Chrome extension files
│       ├── manifest.json         # Extension configuration
│       ├── popup.html           # Extension UI
│       └── popup.js             # Extension logic
│
├── 🔧 UTILITIES & TESTING
│   ├── test_download.py          # Download testing script
│   ├── test_improved_videx.py    # Algorithm testing
│   └── requirements.txt          # Python dependencies
│
└── 📝 DOCUMENTATION
    ├── README.md                 # This file
    └── .gitignore               # Git ignore rules
```

## Dependencies

- **streamlit**: Web application framework
- **opencv-python**: Video processing and computer vision
- **numpy**: Numerical computing
- **scikit-image**: Image processing utilities
- **pywavelets**: Wavelet transform library
- **matplotlib**: Plotting and visualization

## 🛠️ **Troubleshooting**

### **Common Issues by Mode**

#### **📁 Manual Upload Mode:**
1. **Module not found errors**
   - Activate virtual environment: `myenv\Scripts\activate`
   - Reinstall: `pip install -r requirements.txt`

2. **Video upload fails**
   - Supported formats: MP4, AVI, MOV
   - Recommended size: < 100MB
   - Try converting video to MP4 first

3. **Slow processing**
   - Reduce Max Frames (300 → 100)
   - Increase Frame Step (5 → 10)
   - Use shorter clips for testing

#### **🔗 YouTube Analysis Mode:**
1. **Download failures**
   - The enhanced app tries multiple strategies automatically
   - Check internet connection
   - Some videos may have restrictions

2. **"Could not extract enough frames"**
   - Try different YouTube URLs
   - Some very short videos (< 3 seconds) may not work
   - Check video quality/encoding

3. **Multiprocessing errors (Windows)**
   - The current version uses improved error handling
   - Restart the application if issues persist

#### **🌐 Browser Extension Mode:**
1. **Extension not working**
   - Ensure API server is running on port 8001
   - Check `http://localhost:8001` in browser
   - Reload the extension in Chrome settings

2. **"Connection refused" errors**
   - Restart API server: `.\start_api_fixed.bat`
   - Check Windows Firewall settings
   - Ensure port 8001 is not blocked

3. **Analysis fails on certain platforms**
   - Extension works best on YouTube, TikTok, Instagram
   - Some platforms may block video access
   - Try refreshing the page and retry

### **⚡ Performance Tips**

#### **For All Modes:**
- Start with shorter videos (< 30 seconds) for quick testing
- Close memory-intensive applications during analysis
- Use SSD storage for better I/O performance

#### **Mode-Specific Optimizations:**

**📁 Manual Upload:**
- Use Frame Step = 10-15 for faster processing
- Reduce Max Frames for quick tests
- Convert videos to MP4 for better compatibility

**🔗 YouTube Analysis:**
- Set analysis duration to 8-12 seconds for balance
- The app automatically optimizes frame extraction
- Multiple strategies ensure maximum compatibility

**🌐 Browser Extension:**
- Keep API server running for instant analysis
- Extension automatically handles optimization
- Works best with stable internet connection

## 🔬 **VIDEX Algorithm Details**

### **Enhanced AI Detection Features:**
- **Noise Artifact Analysis**: Detects high-frequency patterns typical of AI generation
- **Sharpness Variations**: Identifies unnatural edge consistency changes
- **Motion Flow Analysis**: Detects temporal inconsistencies in movement
- **Brightness Flickering**: Identifies frame-to-frame illumination artifacts
- **Boundary Detection**: Analyzes edge artifacts and compression patterns
- **Color Consistency**: Measures temporal color space stability

### **Scoring Interpretation:**
- **< 0.25**: ✅ **Likely Real** (High/Medium Confidence)
- **0.25 - 0.5**: ⚠️ **Uncertain** (Low Confidence) 
- **> 0.5**: 🚨 **Likely AI/Fake** (Medium/High Confidence)

### **AI Indicators:**
- 🔴 **HIGH** scores (> 0.8) in noise/sharpness = Strong AI indicators
- 🟡 **MEDIUM** scores (0.5-0.8) = Moderate concern
- 🟢 **LOW** scores (< 0.5) = Natural content patterns

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## License

This project is available for educational and research purposes. Please ensure compliance with applicable laws and regulations when using deepfake detection technology.

## 🎓 **Quick Start Guide**

### **Want to test a video file you have?**
```bash
streamlit run app.py
```

### **Want to analyze a YouTube video?**  
```bash
.\run_enhanced_app.bat
```

### **Want to analyze videos while browsing?**
```bash
.\start_api_fixed.bat
# Then install the Chrome extension from chrome_extension_videx/
```

## 🛡️ **Disclaimer**

This tool is designed for **educational and research purposes**. While VIDEX provides sophisticated analysis using advanced computer vision techniques, no deepfake detection system is 100% accurate. 

**Important Notes:**
- Always verify results with multiple methods for critical applications
- The system is optimized for AI-generated content but may produce false positives/negatives
- Continuously updated algorithms improve detection of new AI generation methods
- Results should be interpreted by knowledgeable users who understand the limitations

**Ethical Use:** This tool should be used responsibly to combat misinformation and protect digital authenticity, not to create or spread deceptive content.