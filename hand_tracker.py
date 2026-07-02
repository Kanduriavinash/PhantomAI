import cv2
import mediapipe as mp

class HandTracker:
    def __init__(self, max_hands=1, detection_confidence=0.65, tracking_confidence=0.65):
        """Initialize the MediaPipe Hands wrapper."""
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            model_complexity=1,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None

    def find_hands(self, frame_rgb):
        """Process the frame in RGB format and find hand landmarks."""
        self.results = self.hands.process(frame_rgb)
        return self.results

    def get_landmarks(self):
        """
        Get the raw landmarks and handedness (Left/Right) for the first detected hand.
        
        Returns:
            landmarks: List of 21 landmarks or None if no hand detected.
            handedness: String ('Left' or 'Right') or None.
        """
        if self.results and self.results.multi_hand_landmarks:
            landmarks = self.results.multi_hand_landmarks[0].landmark
            handedness = self.results.multi_handedness[0].classification[0].label
            return landmarks, handedness
        return None, None

    def draw_landmarks(self, frame):
        """Draw landmarks and skeletal connections on the BGR frame."""
        if self.results and self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame, hand_lms, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2), # Landmark circles (green)
                    self.mp_draw.DrawingSpec(color=(255, 255, 255), thickness=1, circle_radius=1) # Connections (white)
                )
        return frame

    def get_hand_center(self, frame_width, frame_height):
        """Get the pixel coordinates of the center of the hand (using Middle Finger MCP)."""
        landmarks, _ = self.get_landmarks()
        if landmarks:
            # Middle finger MCP (landmark 9) is a good approximation of hand center
            center_lm = landmarks[9]
            cx = int(center_lm.x * frame_width)
            cy = int(center_lm.y * frame_height)
            return cx, cy
        return None
