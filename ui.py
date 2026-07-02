import cv2
import numpy as np
import random
import time
import math

class UIManager:
    def __init__(self):
        """Initialize UI Manager to handle HUD and visual effects."""
        self.particles = []
        self.frame_count = 0
        
        # Color palettes (BGR format)
        self.colors = {
            "neon_green": (57, 255, 20),
            "neon_cyan": (255, 255, 0),
            "neon_red": (0, 0, 255),
            "neon_purple": (240, 32, 160),
            "dark_bg": (20, 20, 20),
            "text_white": (245, 245, 245),
            "text_gray": (160, 160, 160)
        }
        
    def draw_hud(self, frame, status_dict):
        """
        Draw a premium glassmorphic HUD on the frame.
        
        status_dict contains keys:
            "camera_connected": bool
            "hand_detected": bool
            "human_detected": bool
            "active_gesture": str
            "camouflage_mode": str
            "fps": float
            "recording": bool
            "background_captured": bool
        """
        self.frame_count += 1
        h, w, _ = frame.shape
        
        # HUD Panel dimensions (Compact layout to fit smaller window heights)
        hud_w, hud_h = 270, 185
        hud_x, hud_y = 15, 15
        
        # 1. Glassmorphic Background Panel (Blend with a semi-transparent dark rectangle)
        overlay = frame.copy()
        cv2.rectangle(overlay, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), self.colors["dark_bg"], -1)
        # Apply the transparency
        cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)
        
        # Draw HUD Panel neon border
        mode_str = status_dict.get("camouflage_mode", "OFF")
        if "Camouflage" in mode_str:
            hud_color = self.colors["neon_green"]
        elif "Ghost" in mode_str:
            hud_color = self.colors["neon_cyan"]
        elif "Freeze" in mode_str:
            hud_color = self.colors["neon_red"]
        else:
            hud_color = self.colors["neon_purple"]
            
        cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), hud_color, 1)
        # Subtle glowing corner highlights
        length = 10
        # Top-left corner
        cv2.line(frame, (hud_x, hud_y), (hud_x + length, hud_y), hud_color, 2)
        cv2.line(frame, (hud_x, hud_y), (hud_x, hud_y + length), hud_color, 2)
        # Top-right corner
        cv2.line(frame, (hud_x + hud_w, hud_y), (hud_x + hud_w - length, hud_y), hud_color, 2)
        cv2.line(frame, (hud_x + hud_w, hud_y), (hud_x + hud_w, hud_y + length), hud_color, 2)
        # Bottom-left corner
        cv2.line(frame, (hud_x, hud_y + hud_h), (hud_x + length, hud_y + hud_h), hud_color, 2)
        cv2.line(frame, (hud_x, hud_y + hud_h), (hud_x, hud_y + hud_h - length), hud_color, 2)
        # Bottom-right corner
        cv2.line(frame, (hud_x + hud_w, hud_y + hud_h), (hud_x + hud_w - length, hud_y + hud_h), hud_color, 2)
        cv2.line(frame, (hud_x + hud_w, hud_y + hud_h), (hud_x + hud_w, hud_y + hud_h - length), hud_color, 2)

        # 2. Draw Text Contents
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Title
        cv2.putText(frame, "PHANTOM AI SYSTEM", (hud_x + 12, hud_y + 22), font, 0.45, hud_color, 2, cv2.LINE_AA)
        cv2.line(frame, (hud_x + 12, hud_y + 28), (hud_x + hud_w - 12, hud_y + 28), self.colors["text_gray"], 1)
        
        # Status Items
        y_offset = hud_y + 46
        spacing = 20
        font_scale = 0.38
        
        # Camera
        cam_status = "CONNECTED" if status_dict.get("camera_connected", False) else "DISCONNECTED"
        cam_color = self.colors["neon_green"] if status_dict.get("camera_connected", False) else self.colors["neon_red"]
        cv2.putText(frame, "Camera :", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, cam_status, (hud_x + 85, y_offset), font, font_scale, cam_color, 1, cv2.LINE_AA)
        
        # Hand Tracker
        y_offset += spacing
        hand_status = "DETECTED" if status_dict.get("hand_detected", False) else "NOT DETECTED"
        hand_color = self.colors["neon_green"] if status_dict.get("hand_detected", False) else self.colors["neon_red"]
        cv2.putText(frame, "Hand   :", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, hand_status, (hud_x + 85, y_offset), font, font_scale, hand_color, 1, cv2.LINE_AA)
        
        # Human Segmenter
        y_offset += spacing
        human_status = "DETECTED" if status_dict.get("human_detected", False) else "NOT DETECTED"
        human_color = self.colors["neon_green"] if status_dict.get("human_detected", False) else self.colors["neon_red"]
        cv2.putText(frame, "Human  :", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, human_status, (hud_x + 85, y_offset), font, font_scale, human_color, 1, cv2.LINE_AA)
        
        # Gesture Detected
        y_offset += spacing
        gesture_str = status_dict.get("active_gesture", "Waiting")
        cv2.putText(frame, "Gesture:", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, gesture_str, (hud_x + 85, y_offset), font, font_scale, hud_color, 1, cv2.LINE_AA)
        
        # Camouflage Mode
        y_offset += spacing
        cv2.putText(frame, "Engine :", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, mode_str, (hud_x + 85, y_offset), font, font_scale, hud_color, 1, cv2.LINE_AA)
        
        # Background Captured
        y_offset += spacing
        bg_status = "CAPTURED" if status_dict.get("background_captured", False) else "PRESS 'B' TO CAPTURE"
        bg_color = self.colors["neon_green"] if status_dict.get("background_captured", False) else self.colors["neon_purple"]
        cv2.putText(frame, "BG Ref :", (hud_x + 12, y_offset), font, font_scale, self.colors["text_white"], 1, cv2.LINE_AA)
        cv2.putText(frame, bg_status, (hud_x + 85, y_offset), font, font_scale, bg_color, 1, cv2.LINE_AA)

        # FPS (Top Right Corner of HUD Panel)
        fps = status_dict.get("fps", 0.0)
        cv2.putText(frame, f"FPS: {fps:.1f}", (hud_x + hud_w - 70, hud_y + 22), font, 0.38, self.colors["text_white"], 1, cv2.LINE_AA)

        # 3. Recording Indicator (Top Right of frame)
        if status_dict.get("recording", False):
            # Blink red dot every 30 frames (approx 1s)
            if (self.frame_count // 15) % 2 == 0:
                cv2.circle(frame, (w - 70, 25), 6, (0, 0, 255), -1)  # Red dot
            cv2.putText(frame, "REC", (w - 55, 30), font, 0.45, self.colors["text_white"], 1, cv2.LINE_AA)
            
        # Draw control cheat-sheet at the bottom left
        help_x, help_y = 15, h - 15
        cv2.putText(frame, "[B] Background | [S] Screenshot | [R] Record | [Q] Quit", (help_x, help_y), font, 0.35, self.colors["text_gray"], 1, cv2.LINE_AA)


    def draw_magic_circle(self, frame, hand_center, active_mode):
        """Draw a small, clean, high-tech target focus reticle around the hand center."""
        if hand_center is None:
            return
            
        cx, cy = hand_center
        # Compact radius for a clean focus symbol
        r = 18
        
        # Color based on active mode
        if active_mode == 1:
            ring_color = self.colors["neon_green"]
        elif active_mode == 2:
            ring_color = self.colors["neon_cyan"]
        elif active_mode == 3:
            ring_color = self.colors["neon_red"]
        else:
            ring_color = self.colors["neon_purple"]
            
        # 1. Draw a thin, clean outer circle
        cv2.circle(frame, (cx, cy), r, ring_color, 1, cv2.LINE_AA)
        
        # 2. Draw 4 clean crosshair ticks (extends from radius 11 to 23)
        tick_inner = 11
        tick_outer = 23
        # Top tick
        cv2.line(frame, (cx, cy - tick_outer), (cx, cy - tick_inner), ring_color, 1, cv2.LINE_AA)
        # Bottom tick
        cv2.line(frame, (cx, cy + tick_inner), (cx, cy + tick_outer), ring_color, 1, cv2.LINE_AA)
        # Left tick
        cv2.line(frame, (cx - tick_outer, cy), (cx - tick_inner, cy), ring_color, 1, cv2.LINE_AA)
        # Right tick
        cv2.line(frame, (cx + tick_inner, cy), (cx + tick_outer, cy), ring_color, 1, cv2.LINE_AA)
        
        # 3. Small center focal point dot
        cv2.circle(frame, (cx, cy), 2, ring_color, -1)

    def emit_hand_particles(self, hand_center, active_mode):
        """Emit glowing particles from the tracked hand center."""
        if hand_center is None:
            return
            
        cx, cy = hand_center
        # Select color based on mode
        if active_mode == 1:
            color = self.colors["neon_green"]
        elif active_mode == 2:
            color = self.colors["neon_cyan"]
        elif active_mode == 3:
            color = self.colors["neon_red"]
        else:
            # Mode 0/waiting: purple particles (fewer)
            if random.random() > 0.3:
                return
            color = self.colors["neon_purple"]
            
        # Add 2 new particles
        for _ in range(2):
            self.particles.append({
                "x": float(cx + random.randint(-15, 15)),
                "y": float(cy + random.randint(-15, 15)),
                "vx": random.uniform(-1.5, 1.5),
                "vy": random.uniform(-3.5, -0.5), # Drift upwards
                "radius": float(random.randint(3, 7)),
                "color": color,
                "lifetime": random.randint(15, 30),
                "max_lifetime": 30
            })

    def emit_body_particles(self, mask, active_mode):
        """Emit particles from the outer contours of the human segmentation mask."""
        if mask is None or np.sum(mask) == 0 or active_mode == 0:
            return
            
        # Find contours of the body
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return
            
        # Select color
        if active_mode == 1:
            color = self.colors["neon_green"]
        elif active_mode == 2:
            color = self.colors["neon_cyan"]
        elif active_mode == 3:
            color = self.colors["neon_red"]
        else:
            return
            
        # Flatten contour points for random selection
        all_pts = []
        for c in contours:
            # Only trace large contours to avoid noise
            if cv2.contourArea(c) > 500:
                for pt in c:
                    all_pts.append(pt[0])
                    
        if not all_pts:
            return
            
        # Choose 3 random points along the contours to emit particles
        num_emit = min(3, len(all_pts))
        emit_pts = random.sample(all_pts, num_emit)
        
        for pt in emit_pts:
            self.particles.append({
                "x": float(pt[0]),
                "y": float(pt[1]),
                "vx": random.uniform(-1.0, 1.0),
                "vy": random.uniform(-2.5, -0.5), # Drift upwards
                "radius": float(random.randint(2, 6)),
                "color": color,
                "lifetime": random.randint(20, 40),
                "max_lifetime": 40
            })

    def update_and_draw_particles(self, frame):
        """Update physics on particle pool and draw them with alpha blending."""
        active_particles = []
        
        # Create an overlay layer for transparent particles
        overlay = frame.copy()
        
        for p in self.particles:
            # Update position
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            
            # Reduce lifetime
            p["lifetime"] -= 1
            
            # Shrink radius as it dies
            p["radius"] = max(1.0, p["radius"] - 0.1)
            
            # If still alive, render and retain
            if p["lifetime"] > 0:
                # Calculate alpha based on remaining lifetime
                alpha = float(p["lifetime"]) / float(p["max_lifetime"])
                
                # Draw on the overlay
                cx, cy = int(p["x"]), int(p["y"])
                rad = int(p["radius"])
                cv2.circle(overlay, (cx, cy), rad, p["color"], -1, cv2.LINE_AA)
                
                # Retain particle
                active_particles.append(p)
                
        # Blend the overlay onto the frame
        # (This achieves smooth glowing particles that blend with the background)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        self.particles = active_particles

if __name__ == "__main__":
    # Test UIManager
    ui = UIManager()
    dummy = np.zeros((480, 640, 3), dtype=np.uint8)
    status = {
        "camera_connected": True,
        "hand_detected": True,
        "human_detected": False,
        "active_gesture": "Thumb Up (Camouflage)",
        "camouflage_mode": "Camouflage (100%)",
        "fps": 30.0,
        "recording": True
    }
    ui.draw_hud(dummy, status)
    ui.draw_magic_circle(dummy, (320, 240), 1)
    ui.emit_hand_particles((320, 240), 1)
    ui.update_and_draw_particles(dummy)
    print("UI module verified successfully.")
