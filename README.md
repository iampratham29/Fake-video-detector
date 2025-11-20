# VIDEX – General Deepfake Detector

A Streamlit-based web application for detecting deepfake videos using advanced computer vision techniques. This detector analyzes video frames without requiring facial recognition, making it suitable for detecting various types of manipulated content.

## Features

- **No Face Required**: Unlike traditional deepfake detectors, VIDEX works on any video content
- **Real-time Analysis**: Upload and analyze videos instantly through a web interface
- **Comprehensive Scoring**: Provides detailed VIDEX scores with confidence levels
- **Customizable Parameters**: Adjust frame sampling and analysis depth
- **Visual Feedback**: Clear classification with color-coded results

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

## Usage

### Running the Application

1. **Start the Streamlit server**
   ```bash
   streamlit run app.py
   ```

2. **Open your web browser**
   - The application will automatically open at `http://localhost:8501`
   - If it doesn't open automatically, navigate to the URL manually

### Using the Detector

1. **Upload a Video**
   - Click "Browse files" or drag and drop your video
   - Supported formats: MP4, AVI, MOV

2. **Configure Analysis Parameters**
   - **Frame Step**: Controls sampling rate (3-15, default: 5)
     - Lower values = more frames analyzed = higher accuracy but slower processing
   - **Max Frames**: Maximum number of frames to analyze (100-500, default: 300)
     - Higher values = more thorough analysis but longer processing time

3. **Run Analysis**
   - Click "Analyze" to start the detection process
   - Wait for frame extraction and VIDEX computation to complete

4. **Interpret Results**
   - **VIDEX Score**: Ranges from 0.0 to 1.0
     - **< 0.3**: Likely Real (Green) ✅
     - **0.3 - 0.6**: Uncertain (Yellow) ⚠️
     - **> 0.6**: Likely Fake (Red) ❌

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

## File Structure

```
Fake-video detector/
├── app.py              # Main Streamlit application
├── utils.py            # Core detection algorithms and utilities
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── myenv/             # Virtual environment (if created)
```

## Dependencies

- **streamlit**: Web application framework
- **opencv-python**: Video processing and computer vision
- **numpy**: Numerical computing
- **scikit-image**: Image processing utilities
- **pywavelets**: Wavelet transform library
- **matplotlib**: Plotting and visualization

## Troubleshooting

### Common Issues

1. **Module not found errors**
   - Ensure virtual environment is activated
   - Reinstall requirements: `pip install -r requirements.txt`

2. **Video upload fails**
   - Check file format (MP4, AVI, MOV supported)
   - Ensure file size is reasonable (< 100MB recommended)

3. **Slow processing**
   - Reduce Max Frames parameter
   - Increase Frame Step parameter
   - Use shorter video clips for testing

4. **Port already in use**
   - Stop other Streamlit instances: `Ctrl+C` in terminal
   - Use different port: `streamlit run app.py --server.port 8502`

### Performance Tips

- Start with smaller videos (< 30 seconds) for quick testing
- Use Frame Step = 10-15 for faster processing on long videos
- Close other applications to free up system memory during analysis

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## License

This project is available for educational and research purposes. Please ensure compliance with applicable laws and regulations when using deepfake detection technology.

## Disclaimer

This tool is designed for educational and research purposes. While VIDEX provides sophisticated analysis, no deepfake detection system is 100% accurate. Always verify results with multiple methods and human expertise for critical applications.