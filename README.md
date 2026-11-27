# PhantomAI – Gesture Controlled AI Camouflage System

Control your invisibility in real-time using AI-powered hand gestures.

PhantomAI is a real-time computer vision application that allows users to trigger advanced visual invisibility effects (Camouflage, Ghost, Freeze) by performing custom hand gestures. Unlike simple green screen techniques or color-based masks, PhantomAI utilizes state-of-the-art AI-based human body segmentation and hand landmark tracking to achieve robust, real-time results directly from a standard webcam.

---

## 🚀 Key Features

*   **Picture-in-Picture (PiP) Comparison Mode**: Displays the full-screen AI effect canvas (Camouflage, Ghost, or Freeze) with a small, neat Picture-in-Picture raw camera overlay (size `180x101` in the top-right corner) as proof of reality.
*   **AI Human Segmentation**: Detects the entire human silhouette and creates a smooth, blurred edge mask.
*   **AI Hand Landmark Tracking**: Tracks hand coordinates in real-time using MediaPipe Hands.
*   **4-State Gesture Controller**:
    *   `Peace` ✌: Normal visibility (OFF).
    *   `Thumb Up` 👍: **Camouflage Mode** (Disappear into the background).
    *   `Open Palm` 🖐: **Ghost Mode** (30% opacity semi-transparency).
    *   `Fist` ✊: **Freeze Mode** (Freezes your body silhouette as a statue while the background continues moving).
*   **Interactive Visual Effects**:
    *   **Auto-Focus Reticle**: A clean, camera-style focus reticle drawn around the hand wrist/palm during tracking.
*   **Programmatic Audio Synth**: Synthesizes a futuristic "WHOOSH!" transition sound programmatically without external media assets.
*   **Video Recording & Screenshots**: Record MP4 video demos or save high-quality PNG snapshots of the standard 16:9 comparative screen.
*   **Cyberpunk HUD**: Displays system status (Camera, Hand, Human, active Gesture, active Mode, and FPS) on a semi-transparent panel.

---

## 🛠️ Technology Stack

*   **Python 3.12**
*   **OpenCV**: Real-time image processing, frame loop, video writing, and UI rendering.
*   **MediaPipe**: Real-time AI Hand tracking and Selfie segmentation solutions.
*   **NumPy**: Fast matrix operations and DSP audio waveform generation.
*   **Wave & Struct**: Outputting synthesized audio to WAV format.
*   **WinSound**: Windows-native asynchronous audio playback.

---

## 📁 File Structure

```
PhantomAI/
│
├── app.py             # Main application orchestrator & loop
├── camera.py          # OpenCV Camera class (webcam handling, FPS, mirroring)
├── hand_tracker.py    # MediaPipe Hands wrapper
├── segmenter.py       # MediaPipe Selfie Segmentation wrapper
├── gesture.py         # Custom gesture heuristics & debouncer
├── camouflage.py      # Blending formulas for Camouflage, Ghost, & Freeze
├── ui.py              # HUD panel, Magic Circle, and Particle system
├── utils.py           # Directory initialization & sound synthesizer
│
├── assets/            # Programmatically generated WAV files
├── screenshots/       # Saved image snapshots
├── demo/              # Recorded video files (.mp4)
├── models/            # Placeholder directory for models
│
├── requirements.txt   # Python dependency list
└── README.md          # User manual
```

---

## ⌨️ Controls & Key Bindings

| Key | Action | Description |
| :--- | :--- | :--- |
| **`B`** | **Save Background** | Capture the empty background. Do this first by moving out of frame! |
| **`S`** | **Screenshot** | Capture the side-by-side comparative frame and save to `screenshots/` |
| **`R`** | **Record Video** | Start or stop video recording. Saves side-by-side clips to `demo/` |
| **`Q`** or **`ESC`** | **Quit** | Gracefully close application and release resources. |

---

## 🖐 Hand Gesture Controls

Ensure your hand is clearly visible to the webcam to trigger the modes:

| Gesture | Image Mapping | Mode Triggered | Description |
| :--- | :---: | :---: | :--- |
| **Peace Sign ✌** | Index & Middle open, others closed | **Normal / OFF** | Fades the user back to fully visible. |
| **Thumb Up 👍** | Thumb open pointing up, others closed | **Camouflage** | User becomes 100% invisible (replaced by background). |
| **Open Palm 🖐** | All 5 fingers extended | **Ghost** | User becomes a translucent phantom (30% opacity). |
| **Fist ✊** | All 5 fingers closed | **Freeze** | Freezes the body silhouette in place. Live user becomes invisible. |

---

## ⚙️ Installation & Running

### Prerequisites

- Python 3.12 recommended
- A working webcam
- A desktop environment with camera access

### 1. Clone the repository

```bash
git clone https://github.com/Kanduriavinash/PhantomAI.git
cd PhantomAI
```

### 2. Create a virtual environment and install dependencies

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the application

```bash
python app.py
```

### 4. Calibrate the background and try the gestures

1. Start the app and move out of the camera view so the camera sees only the empty background.
2. Press **B** to capture the empty background.
3. Step back into the frame and try the supported gestures:
   - **Peace sign ✌** — normal visibility
   - **Thumbs up 👍** — camouflage
   - **Open palm 🖐** — ghost mode
   - **Fist ✊** — freeze effect
4. Press **S** to save a screenshot, **R** to start or stop recording, and **Q** or **Esc** to quit.

