import cv2
import time

class Camera:
    def __init__(self, src=0, width=1280, height=720):
        """Initialize the camera source and set properties."""
        self.src = src
        self.cap = cv2.VideoCapture(self.src)
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        # Get actual resolution (in case webcam doesn't support requested size)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # FPS estimation variables
        self.prev_time = time.time()
        self.fps = 0.0
        self.fps_smoothing = 0.9  # Exponential moving average smoothing factor
        
        # Warmup the camera sensor
        for _ in range(5):
            self.cap.read()

    def is_opened(self):
        """Check if camera initialized successfully."""
        return self.cap.isOpened()

    def read(self):
        """Read a frame and update the FPS counter."""
        success, frame = self.cap.read()
        if not success:
            return False, None
        
        # Calculate smoothed FPS
        current_time = time.time()
        time_diff = current_time - self.prev_time
        if time_diff > 0:
            instant_fps = 1.0 / time_diff
            self.fps = (self.fps * self.fps_smoothing) + (instant_fps * (1.0 - self.fps_smoothing))
        self.prev_time = current_time
        
        # Mirror the frame horizontally for natural user interaction
        frame = cv2.flip(frame, 1)
        
        return True, frame

    def get_fps(self):
        """Get the current smoothed FPS."""
        return self.fps

    def get_resolution(self):
        """Get the actual camera width and height."""
        return self.width, self.height

    def release(self):
        """Release the camera capture."""
        if self.cap:
            self.cap.release()

if __name__ == "__main__":
    cam = Camera()
    if cam.is_opened():
        print(f"Camera opened at {cam.get_resolution()}")
        success, frame = cam.read()
        if success:
            print(f"Successfully read a frame of shape {frame.shape}")
        cam.release()
    else:
        print("Failed to open camera.")
