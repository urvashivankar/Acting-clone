import mediapipe as mp
import cv2
import numpy as np
from typing import Optional, NamedTuple
import logging

from src.acting_clone.config import settings

logger = logging.getLogger(__name__)

class PoseEstimator:
    def __init__(self):
        """Initialize the MediaPipe Pose estimator with settings."""
        self.mp_pose = mp.solutions.pose
        try:
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=settings.MODEL_COMPLEXITY,
                smooth_landmarks=settings.SMOOTH_LANDMARKS,
                min_detection_confidence=settings.MIN_DETECTION_CONFIDENCE,
                min_tracking_confidence=settings.MIN_TRACKING_CONFIDENCE
            )
            logger.info("PoseEstimator initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize PoseEstimator: {e}")
            raise

    def process_frame(self, frame: np.ndarray) -> NamedTuple:
        """
        Process a BGR frame and return pose landmarks.
        
        Args:
            frame: Input image in BGR format.
            
        Returns:
            MediaPipe pose results.
        """
        # Convert the BGR image to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the image and find landmarks
        results = self.pose.process(frame_rgb)
        
        return results
    
    def close(self):
        """Release resources."""
        self.pose.close()
