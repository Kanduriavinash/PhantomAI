import cv2
import mediapipe as mp
import numpy as np

class Segmenter:
    def __init__(self, model_selection=0):
        """
        Initialize the Selfie Segmenter.
        
        model_selection:
            0 - General model (faster, works well for standard distance)
            1 - Landscape model (slower, better edge detection at different ranges)
        """
        self.mp_selfie = mp.solutions.selfie_segmentation
        self.segmenter = self.mp_selfie.SelfieSegmentation(model_selection=model_selection)

    def get_mask(self, frame_rgb, threshold=0.5, smooth=True):
        """
        Processes the RGB frame and returns a binary segmentation mask.
        
        Args:
            frame_rgb: NumPy array of the input image in RGB format.
            threshold: Probability threshold above which a pixel is considered part of the human body.
            smooth: Boolean to apply post-processing morphological operations and blur to clean edges.
            
        Returns:
            binary_mask: 2D NumPy array of type uint8 (1 for body, 0 for background).
        """
        results = self.segmenter.process(frame_rgb)
        
        if results.segmentation_mask is None:
            # Return an empty mask if detection fails
            h, w, _ = frame_rgb.shape
            return np.zeros((h, w), dtype=np.uint8)
            
        # Threshold the probability map to get binary mask
        mask = (results.segmentation_mask > threshold).astype(np.uint8)
        
        if smooth:
            # Apply morphological opening to remove small noise dots
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            
            # Apply morphological closing to fill small holes inside the body
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            
            # Dilate slightly to make sure the body edges are fully covered
            mask = cv2.dilate(mask, kernel, iterations=1)
            
        return mask
        
    def apply_mask_blur(self, mask, blur_ksize=15):
        """
        Applies a Gaussian blur to the binary mask to get a soft alpha blend mask.
        
        Returns:
            soft_mask: 2D float array (0.0 to 1.0) with smooth blurred edges.
        """
        if blur_ksize % 2 == 0:
            blur_ksize += 1
        # Convert mask to float for soft blending
        mask_float = mask.astype(np.float32)
        soft_mask = cv2.GaussianBlur(mask_float, (blur_ksize, blur_ksize), 0)
        return np.clip(soft_mask, 0.0, 1.0)

if __name__ == "__main__":
    import time
    # Quick sanity check
    seg = Segmenter()
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    t0 = time.time()
    mask = seg.get_mask(dummy_frame)
    print(f"Segmented dummy frame in {(time.time() - t0)*1000:.2f}ms, mask shape: {mask.shape}")
