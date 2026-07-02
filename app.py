import cv2
import numpy as np
import os
import time
import datetime
import winsound

# Import PhantomAI modules
from utils import generate_sound_assets
from camera import Camera
from hand_tracker import HandTracker
from segmenter import Segmenter
from gesture import GestureRecognizer
from camouflage import CamouflageEngine
from ui import UIManager

def play_sound_async():
    """Play the generated WHOOSH sound asynchronously without blocking the loop."""
    sound_path = os.path.join("assets", "whoosh.wav")
    if os.path.exists(sound_path):
        try:
            winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception as e:
            print(f"Error playing sound: {e}")

def main():
    # 1. Initialize folders and generate synthesised WAV sound
    generate_sound_assets()
    
    # 2. Initialize Core Modules
    cam = Camera(src=0, width=1280, height=720)
    if not cam.is_opened():
        print("CRITICAL ERROR: Could not open webcam source. Exiting.")
        return
        
    width, height = cam.get_resolution()
    print(f"Camera initialized successfully at resolution: {width}x{height}")
    
    # Calculate compact 16:9 display dimensions (800x450 fits comfortably on any screen)
    display_h = 450
    display_w = int(width * (display_h / height))
    print(f"Display window size: {display_w}x{display_h}")
    
    hand_tracker = HandTracker()
    segmenter = Segmenter(model_selection=0)
    gesture_rec = GestureRecognizer(debounce_frames=8)
    cam_engine = CamouflageEngine(fade_speed=0.06)
    ui_manager = UIManager()
    
    # 3. Setup Recording and Snapshot states
    recording = False
    video_writer = None
    
    # Create the display window and make it resizeable and locked to aspect ratio
    window_name = "PhantomAI - Gesture Controlled AI Camouflage System"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
    cv2.resizeWindow(window_name, display_w, display_h)
    
    # Visual banner notification timer
    bg_notification_endtime = 0.0
    
    print("\n=======================================================")
    print("PhantomAI System Running (Picture-in-Picture Mode).")
    print("Controls:")
    print("  [B] - Capture & Save Empty Background (Do this first!)")
    print("  [S] - Save Screenshot to screenshots/")
    print("  [R] - Toggle Video Recording to demo/")
    print("  [Q] - Quit Application")
    print("=======================================================\n")
    
    while True:
        # Read frame
        success, frame = cam.read()
        if not success:
            print("Failed to grab camera frame.")
            break
            
        # Convert frame to RGB for MediaPipe pipeline
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 1. Human Body Segmentation
        mask = segmenter.get_mask(rgb_frame, threshold=0.45, smooth=True)
        human_detected = np.sum(mask) > 1000
        
        # 2. Hand tracking
        hand_tracker.find_hands(rgb_frame)
        landmarks, handedness = hand_tracker.get_landmarks()
        hand_detected = landmarks is not None
        
        # 3. Gesture recognition & mode updates
        gesture_str, active_mode, mode_changed = gesture_rec.update(landmarks, handedness)
        
        # Play whoosh sound on any mode change event
        if mode_changed:
            play_sound_async()
            
        # 4. Process invisibility/visual blending (at full resolution for model precision)
        out_frame = cam_engine.process(frame, mask, active_mode)
        
        # 5. Downscale the main processed frame to display size (800x450)
        out_resized = cv2.resize(out_frame, (display_w, display_h))
        mask_resized = cv2.resize(mask, (display_w, display_h), interpolation=cv2.INTER_NEAREST)
        
        # 6. Apply UI and VFX directly on the display frame for high definition text
        hand_center_scaled = None
        if hand_detected:
            hand_center = hand_tracker.get_hand_center(width, height)
            if hand_center:
                # Scale hand center coordinates to the display resolution
                cx_scaled = int(hand_center[0] * (display_w / width))
                cy_scaled = int(hand_center[1] * (display_h / height))
                hand_center_scaled = (cx_scaled, cy_scaled)
                
                ui_manager.draw_magic_circle(out_resized, hand_center_scaled, active_mode)
                
        # Render HUD overlay on the active effect panel (Top-Left)
        mode_names = ["OFF (Visible)", "Camouflage (Invisibility)", "Ghost (Semi-transparent)", "Freeze (Locked Statue)"]
        status = {
            "camera_connected": cam.is_opened(),
            "hand_detected": hand_detected,
            "human_detected": human_detected,
            "active_gesture": gesture_str,
            "camouflage_mode": mode_names[active_mode],
            "fps": cam.get_fps(),
            "recording": recording,
            "background_captured": cam_engine.saved_bg is not None
        }
        ui_manager.draw_hud(out_resized, status)
        
        # 7. Check background reference error alerts
        current_time = time.time()
        if active_mode > 0 and cam_engine.saved_bg is None:
            # Draw a prominent blinking red banner if they try to turn invisible without background
            if (ui_manager.frame_count // 10) % 2 == 0:
                font = cv2.FONT_HERSHEY_SIMPLEX
                cv2.rectangle(out_resized, (display_w // 2 - 250, display_h // 2 - 25), 
                              (display_w // 2 + 250, display_h // 2 + 15), (0, 0, 100), -1)
                cv2.rectangle(out_resized, (display_w // 2 - 250, display_h // 2 - 25), 
                              (display_w // 2 + 250, display_h // 2 + 15), (0, 0, 255), 2)
                cv2.putText(out_resized, "ALERT: CAPTURE BACKGROUND REFERENCE! [B]", 
                            (display_w // 2 - 230, display_h // 2), font, 0.45, (0, 0, 255), 1, cv2.LINE_AA)
                            
        # Render a confirmation notification banner when background is captured
        if current_time < bg_notification_endtime:
            font = cv2.FONT_HERSHEY_SIMPLEX
            cv2.rectangle(out_resized, (display_w // 2 - 150, display_h - 75), 
                          (display_w // 2 + 150, display_h - 45), (20, 100, 20), -1)
            cv2.rectangle(out_resized, (display_w // 2 - 150, display_h - 75), 
                          (display_w // 2 + 150, display_h - 45), (57, 255, 20), 1)
            cv2.putText(out_resized, "BACKGROUND CAPTURED!", 
                        (display_w // 2 - 110, display_h - 55), font, 0.45, (57, 255, 20), 1, cv2.LINE_AA)
            
        # 8. Create Picture-in-Picture (PiP) raw camera overlay in the top-right corner
        pip_w = 180
        pip_h = int(pip_w * (height / width)) # maintains 16:9 aspect ratio (~101px)
        pip_resized = cv2.resize(frame, (pip_w, pip_h))
        
        # Position PiP in the top-right corner
        x_offset = display_w - pip_w - 15
        y_offset = 15
        
        # Overlay the PiP raw frame onto out_resized
        out_resized[y_offset : y_offset + pip_h, x_offset : x_offset + pip_w] = pip_resized
        
        # Draw a thin white border around the PiP frame
        cv2.rectangle(out_resized, (x_offset, y_offset), (x_offset + pip_w - 1, y_offset + pip_h - 1), (255, 255, 255), 1)
        
        # Draw tiny label "RAW CAM" on top of the PiP frame for clarity
        cv2.putText(out_resized, "RAW CAM", (x_offset + 5, y_offset + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1, cv2.LINE_AA)

        # 9. Draw full window neon highlight border based on active mode
        border_color = ui_manager.colors["neon_purple"]
        if active_mode == 1:
            border_color = ui_manager.colors["neon_green"]
        elif active_mode == 2:
            border_color = ui_manager.colors["neon_cyan"]
        elif active_mode == 3:
            border_color = ui_manager.colors["neon_red"]
            
        cv2.rectangle(out_resized, (0, 0), (display_w - 1, display_h - 1), border_color, 2)
        cv2.putText(out_resized, "PHANTOM AI ACTIVE VIEW", (display_w - 190, display_h - 15), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, border_color, 1, cv2.LINE_AA)
        
        # 10. Display frame
        cv2.imshow(window_name, out_resized)
        
        # 11. Handle video writing (records the active view with the PiP camera!)
        if recording and video_writer is not None:
            video_writer.write(out_resized)
            
        # 12. Key press bindings
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q') or key == ord('Q') or key == 27:  # Q or Escape
            print("System shutdown command received.")
            break
            
        elif key == ord('b') or key == ord('B'):
            # Save background reference frame
            success_bg = cam_engine.set_background(frame)
            if success_bg:
                bg_notification_endtime = time.time() + 2.0
                play_sound_async()
                print("Empty background saved successfully.")
            else:
                print("Failed to save background reference.")
                
        elif key == ord('s') or key == ord('S'):
            # Screenshot capture (saves the active view with PiP)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            shot_path = os.path.join("screenshots", f"screenshot_{timestamp}.png")
            cv2.imwrite(shot_path, out_resized)
            play_sound_async()
            print(f"Screenshot saved to: {shot_path}")
            
        elif key == ord('r') or key == ord('R'):
            # Toggle Video Recording
            if not recording:
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                vid_path = os.path.join("demo", f"demo_{timestamp}.mp4")
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                # Record size is display_w x display_h
                video_writer = cv2.VideoWriter(vid_path, fourcc, 25.0, (display_w, display_h))
                recording = True
                play_sound_async()
                print(f"Video recording started. Saving to: {vid_path}")
            else:
                recording = False
                if video_writer is not None:
                    video_writer.release()
                    video_writer = None
                play_sound_async()
                print("Video recording stopped and finalized.")

    # 13. Cleanup resources
    print("Cleaning up camera and windows...")
    if video_writer is not None:
        video_writer.release()
    cam.release()
    cv2.destroyAllWindows()
    print("PhantomAI System shutdown completed.")

if __name__ == "__main__":
    main()
