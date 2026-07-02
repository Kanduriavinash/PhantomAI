import cv2
import numpy as np

class CamouflageEngine:
    def __init__(self, fade_speed=0.05):
        """
        Initialize the Camouflage Engine.
        
        fade_speed: The change in alpha per frame (0.05 at 30 FPS takes ~0.3 seconds).
        """
        self.fade_speed = fade_speed
        self.alpha = 0.0
        self.active_mode = 0       # Current target mode (0: OFF, 1: Camouflage, 2: Ghost, 3: Freeze)
        self.transition_mode = 1   # Mode we are currently fading in/out (defaults to 1)
        
        # Stored frames/masks
        self.saved_bg = None
        self.frozen_frame = None
        self.frozen_mask = None

    def set_background(self, frame):
        """Save the current frame as the empty background reference."""
        if frame is not None:
            self.saved_bg = frame.copy()
            return True
        return False

    def trigger_freeze(self, frame, mask):
        """Lock the current frame and mask for Freeze Mode statue effect."""
        if frame is not None and mask is not None:
            self.frozen_frame = frame.copy()
            self.frozen_mask = mask.copy()
            return True
        return False

    def reset_freeze(self):
        """Clear frozen assets."""
        self.frozen_frame = None
        self.frozen_mask = None

    def update_alpha(self, target_mode):
        """Smoothly step alpha towards 1.0 (if mode > 0) or 0.0 (if mode == 0)."""
        target_alpha = 1.0 if target_mode > 0 else 0.0
        
        if self.alpha < target_alpha:
            self.alpha = min(1.0, self.alpha + self.fade_speed)
        elif self.alpha > target_alpha:
            self.alpha = max(0.0, self.alpha - self.fade_speed)
            
        return self.alpha

    def process(self, frame, mask, target_mode):
        """
        Blend the live frame with background assets using soft-edged segmentation masks.
        
        Args:
            frame: Raw webcam frame (BGR).
            mask: Binary human mask (1 for body, 0 for background).
            target_mode: Mode to transition to.
            
        Returns:
            blended_frame: Processed frame with visual effects.
        """
        # Save previous mode for triggering freeze
        prev_mode = self.active_mode
        self.active_mode = target_mode
        
        # If we enter a non-visible mode, remember it as the active transition effect
        if target_mode > 0:
            self.transition_mode = target_mode
            
        # If transitioning into Freeze mode, capture the frozen frame and mask at that frame
        if target_mode == 3 and prev_mode != 3:
            self.trigger_freeze(frame, mask)
        elif target_mode != 3 and prev_mode == 3:
            # Clean up freeze assets when exiting Freeze mode
            self.reset_freeze()
            
        # Update transition alpha
        self.update_alpha(target_mode)
        
        # If no background has been saved, we cannot apply camouflage
        if self.saved_bg is None:
            return frame.copy()
            
        h, w, c = frame.shape
        
        # 1. Create a soft feathered mask for the live body to remove pixelated edges
        mask_f = mask.astype(np.float32)
        soft_mask = cv2.GaussianBlur(mask_f, (15, 15), 0)
        soft_mask = np.clip(soft_mask, 0.0, 1.0)
        soft_mask_3d = np.expand_dims(soft_mask, axis=2)
        
        # 2. Perform blending based on transition_mode (the active or fading-out effect)
        if self.transition_mode == 1:
            # MODE 1: Camouflage (Disappear)
            # Output = (1 - alpha * mask) * live_frame + (alpha * mask) * background
            blend_factor = self.alpha * soft_mask_3d
            out_frame = (1.0 - blend_factor) * frame + blend_factor * self.saved_bg
            
        elif self.transition_mode == 2:
            # MODE 2: Ghost (Semi-transparent)
            # We want the user to fade to 30% opacity (70% background)
            # blend_factor = alpha * 0.7 * mask
            blend_factor = (self.alpha * 0.7) * soft_mask_3d
            out_frame = (1.0 - blend_factor) * frame + blend_factor * self.saved_bg
            
        elif self.transition_mode == 3:
            # MODE 3: Freeze (Statue)
            if self.frozen_frame is None or self.frozen_mask is None:
                return frame.copy()
                
            # Create soft feathered mask for the frozen body
            frozen_mask_f = self.frozen_mask.astype(np.float32)
            soft_frozen_mask = cv2.GaussianBlur(frozen_mask_f, (15, 15), 0)
            soft_frozen_mask = np.clip(soft_frozen_mask, 0.0, 1.0)
            frozen_mask_3d = np.expand_dims(soft_frozen_mask, axis=2)
            
            # Step A: Camouflage the live user (fade them out of the background)
            live_blend = self.alpha * soft_mask_3d
            live_camouflaged = (1.0 - live_blend) * frame + live_blend * self.saved_bg
            
            # Step B: Fade in the frozen body on top of the live camouflaged output
            frozen_blend = self.alpha * frozen_mask_3d
            out_frame = (1.0 - frozen_blend) * live_camouflaged + frozen_blend * self.frozen_frame
            
        else:
            out_frame = frame.copy()
            
        return np.clip(out_frame, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    # Test stub
    engine = CamouflageEngine()
    bg = np.ones((480, 640, 3), dtype=np.uint8) * 100
    frame = np.ones((480, 640, 3), dtype=np.uint8) * 200
    mask = np.zeros((480, 640), dtype=np.uint8)
    mask[100:300, 200:400] = 1
    
    engine.set_background(bg)
    out = engine.process(frame, mask, 1) # process camouflage
    print(f"Engine processed. Alpha: {engine.alpha:.2f}, Output mean: {out.mean():.2f}")
