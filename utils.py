import os
import wave
import struct
import numpy as np

def init_directories():
    """Create project directories if they do not exist."""
    directories = [
        "assets",
        "screenshots",
        "demo",
        "models"
    ]
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")

def generate_sound_assets():
    """Generate the WHOOSH sound effect programmatically using NumPy and wave."""
    init_directories()
    sound_path = os.path.join("assets", "whoosh.wav")
    
    if os.path.exists(sound_path):
        return

    print("Generating WHOOSH sound asset...")
    sample_rate = 44100
    duration = 0.8  # seconds
    num_samples = int(sample_rate * duration)
    
    t = np.linspace(0, duration, num_samples, endpoint=False)
    
    # Futuristic frequency sweep: sweeps from 180Hz up to 700Hz and back to 100Hz
    freq = 180 + 520 * np.sin(np.pi * (t / duration))
    phase = 2 * np.pi * np.cumsum(freq) / sample_rate
    sine_wave = np.sin(phase)
    
    # White noise for the atmospheric wind effect
    noise = np.random.normal(0, 0.25, num_samples)
    
    # Blend sine sweep and noise
    signal = 0.4 * sine_wave + 0.6 * noise
    
    # Apply a smooth bell envelope to rise quickly (in 0.2s) and fade out
    envelope = np.exp(-((t - 0.2) / 0.22) ** 2)
    signal = signal * envelope
    
    # Normalize to prevent clipping
    max_val = np.max(np.abs(signal))
    if max_val > 0:
        signal = signal / max_val
        
    audio_data = (signal * 32767).astype(np.int16)
    
    # Save as 16-bit Mono PCM WAV
    try:
        with wave.open(sound_path, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            # Write bytes
            for val in audio_data:
                wav_file.writeframesraw(struct.pack('<h', val))
        print(f"Generated sound asset at: {sound_path}")
    except Exception as e:
        print(f"Failed to generate sound asset: {e}")

if __name__ == "__main__":
    generate_sound_assets()
