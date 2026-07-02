import math

class GestureRecognizer:
    def __init__(self, debounce_frames=8):
        """Initialize gesture recognizer with a debouncer."""
        self.debounce_frames = debounce_frames
        
        # Debounce tracking variables
        self.current_gesture = "Waiting"
        self.active_mode = 0  # 0: Visible, 1: Camouflage, 2: Ghost, 3: Freeze
        
        self.candidate_gesture = "Waiting"
        self.candidate_count = 0
        
        # Mapping from gesture name to mode
        self.gesture_to_mode = {
            "Peace (Visible Again)": 0,
            "Thumb Up (Camouflage)": 1,
            "Open Palm (Ghost)": 2,
            "Fist (Freeze)": 3
        }

    def _calculate_distance(self, lm1, lm2):
        """Calculate 3D Euclidean distance between two landmarks."""
        return math.sqrt((lm1.x - lm2.x)**2 + (lm1.y - lm2.y)**2 + (lm1.z - lm2.z)**2)

    def detect_finger_states(self, landmarks, handedness):
        """
        Determine if each of the 5 fingers is open (True) or closed (False).
        
        Landmarks index:
        Thumb: 4 (TIP), 3 (IP), 2 (MCP), 1 (CMC)
        Index: 8 (TIP), 7 (DIP), 6 (PIP), 5 (MCP)
        Middle: 12 (TIP), 11 (DIP), 10 (PIP), 9 (MCP)
        Ring: 16 (TIP), 15 (DIP), 14 (PIP), 13 (MCP)
        Pinky: 20 (TIP), 19 (DIP), 18 (PIP), 17 (MCP)
        Wrist: 0
        """
        # Scale-invariant hand reference: distance between wrist (0) and middle finger MCP (9)
        hand_scale = self._calculate_distance(landmarks[0], landmarks[9])
        if hand_scale == 0:
            hand_scale = 0.001
            
        # 4 Fingers: Index, Middle, Ring, Pinky
        # Standard check: Tip Y is above (smaller in OpenCV Y coordinates) PIP Y
        index_open = landmarks[8].y < landmarks[6].y
        middle_open = landmarks[12].y < landmarks[10].y
        ring_open = landmarks[16].y < landmarks[14].y
        pinky_open = landmarks[20].y < landmarks[18].y
        
        # Thumb check:
        # Distance ratio check (distance from thumb tip to index MCP relative to hand scale)
        dist_thumb_tip_to_index_mcp = self._calculate_distance(landmarks[4], landmarks[5])
        ratio = dist_thumb_tip_to_index_mcp / hand_scale
        
        # Handedness-based direction check as a secondary cue (palm facing camera)
        # For a right hand (mirrored to look like a right/left hand), thumb is extended sideways
        # Usually, a ratio > 0.55 indicates thumb is open/extended.
        thumb_open = ratio > 0.55
        
        return [thumb_open, index_open, middle_open, ring_open, pinky_open]

    def recognize_gesture(self, landmarks, handedness):
        """
        Classifies the open fingers pattern into a recognized gesture.
        
        Finger Pattern: [Thumb, Index, Middle, Ring, Pinky]
        """
        if not landmarks:
            return "Waiting"
            
        finger_states = self.detect_finger_states(landmarks, handedness)
        thumb, index, middle, ring, pinky = finger_states
        
        # 1. Open Palm: Index, Middle, Ring, Pinky all open (Thumb state optional)
        if index and middle and ring and pinky:
            return "Open Palm (Ghost)"
            
        # 2. Fist: All fingers closed
        if not thumb and not index and not middle and not ring and not pinky:
            return "Fist (Freeze)"
            
        # 3. Peace / V Sign: Index and Middle open, Ring and Pinky closed. Thumb can be either (usually closed or open)
        if index and middle and not ring and not pinky:
            return "Peace (Visible Again)"
            
        # 4. Thumb Up: Thumb open, all others closed
        if thumb and not index and not middle and not ring and not pinky:
            # Check that the thumb is pointing upwards (Thumb Tip Y < Thumb MCP Y)
            if landmarks[4].y < landmarks[2].y:
                return "Thumb Up (Camouflage)"
                
        return "Waiting"

    def update(self, landmarks, handedness):
        """
        Updates the recognizer state with the current frame's landmarks.
        Applies a debouncing filter to avoid flickering.
        
        Returns:
            confirmed_gesture: The currently debounced active gesture.
            active_mode: The AI mode associated with the confirmed gesture (or previous mode if waiting).
            mode_changed: True if the active mode transitioned in this frame.
        """
        raw_gesture = self.recognize_gesture(landmarks, handedness)
        mode_changed = False
        
        if raw_gesture == "Waiting" or raw_gesture == self.current_gesture:
            # Reset candidate tracking
            self.candidate_gesture = "Waiting"
            self.candidate_count = 0
        else:
            # We detected a gesture different from the current confirmed gesture
            if raw_gesture == self.candidate_gesture:
                self.candidate_count += 1
                if self.candidate_count >= self.debounce_frames:
                    # Candidate gesture confirmed!
                    self.current_gesture = self.candidate_gesture
                    new_mode = self.gesture_to_mode.get(self.current_gesture, self.active_mode)
                    if new_mode != self.active_mode:
                        self.active_mode = new_mode
                        mode_changed = True
                    self.candidate_count = 0
            else:
                # Start tracking new candidate
                self.candidate_gesture = raw_gesture
                self.candidate_count = 1
                
        return self.current_gesture, self.active_mode, mode_changed
