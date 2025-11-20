const backendUrl = "http://localhost:8001/analyze_yt";

const urlDiv = document.getElementById("url");
const statusDiv = document.getElementById("status");
const resultDiv = document.getElementById("result");
const analyzeBtn = document.getElementById("analyzeBtn");

let currentVideoUrl = null;

// Get current tab URL
chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
  const tab = tabs[0];
  if (!tab || !tab.url) {
    urlDiv.textContent = "No active tab.";
    analyzeBtn.disabled = true;
    return;
  }

  currentVideoUrl = tab.url;
  urlDiv.textContent = `Current URL:\n${currentVideoUrl}`;

  // Check YouTube URL patterns (/watch, /shorts, youtu.be)
  const isYouTubeVideo =
    currentVideoUrl.includes("youtube.com/watch") ||
    currentVideoUrl.includes("youtube.com/shorts") ||
    currentVideoUrl.includes("youtu.be/");

  if (!isYouTubeVideo) {
    statusDiv.textContent = "Open a YouTube video to analyze.";
    analyzeBtn.disabled = true;
  } else {
    statusDiv.textContent = "";
    analyzeBtn.disabled = false;
  }
});

analyzeBtn.addEventListener("click", async () => {
  if (!currentVideoUrl) return;

  analyzeBtn.disabled = true;
  statusDiv.textContent = "Analyzing… (this may take a few seconds)";
  resultDiv.textContent = "";

  try {
    const body = JSON.stringify({
      url: currentVideoUrl,
      max_duration: 12 // analyze first 12 seconds
    });

    const response = await fetch(backendUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(`HTTP ${response.status}: ${text}`);
    }

    const data = await response.json();
    const videx = data.videx?.toFixed(3);

    let interpText = "";
    const confidence = data.confidence || "Unknown";
    
    if (data.interpretation === "likely_real") {
      interpText = `✅ Likely Real (${confidence} Confidence)`;
    } else if (data.interpretation === "uncertain") {
      interpText = `⚠️ Uncertain (${confidence} Confidence)`;
    } else if (data.interpretation === "likely_fake") {
      interpText = `🚨 Likely AI/Fake (${confidence} Confidence)`;
    } else {
      interpText = "ℹ️ Unknown";
    }

    statusDiv.textContent = interpText;

    // Enhanced result display
    let resultText = [
      `VIDEX Score: ${videx} (${data.frames_analyzed || 'N/A'} frames analyzed)`,
      "",
      `Component Scores:`,
      `• Noise artifacts:    ${data.noise.toFixed(3)} ${data.noise > 0.8 ? '🔴 HIGH' : data.noise > 0.5 ? '🟡' : '🟢'}`,
      `• Sharpness vars:     ${data.sharp.toFixed(3)} ${data.sharp > 0.8 ? '🔴 HIGH' : data.sharp > 0.5 ? '🟡' : '🟢'}`,
      `• Motion flow:        ${data.flow.toFixed(3)} ${data.flow > 0.6 ? '🔴 HIGH' : data.flow > 0.3 ? '🟡' : '🟢'}`,
      `• Brightness flicker: ${data.flicker.toFixed(3)} ${data.flicker > 0.5 ? '🔴 HIGH' : data.flicker > 0.3 ? '🟡' : '🟢'}`,
      `• Boundary artifacts: ${data.boundary.toFixed(3)}`,
      `• Color consistency:  ${data.color.toFixed(3)}`
    ];

    // Add AI indicators if available
    if (data.analysis && data.analysis.dominant_artifacts && data.analysis.dominant_artifacts.length > 0) {
      resultText.push("", "🤖 AI Indicators Detected:");
      data.analysis.dominant_artifacts.forEach(artifact => {
        resultText.push(`• ${artifact}`);
      });
    }

    resultDiv.textContent = resultText.join("\n");

  } catch (err) {
    console.error(err);
    statusDiv.textContent = "Error while analyzing.";
    resultDiv.textContent = String(err);
  } finally {
    analyzeBtn.disabled = false;
  }
});
