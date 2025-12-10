import cv2
import time
import logging
import sys

from src.acting_clone.config import settings
from src.acting_clone.core.pose_estimator import PoseEstimator
from src.acting_clone.ui.visualizer import Visualizer
from src.acting_clone.utils import geometry

logger = logging.getLogger(__name__)

class CloneTrackerApp:
    def __init__(self):
        self.running = False
        self.pose_estimator = None
        self.visualizer = None
        self.cap = None
        self.start_time = 0.0
        self.frame_count = 0

    def run(self):
        """Run the application main loop."""
        try:
            self._setup()
            self._main_loop()
        except KeyboardInterrupt:
            logger.info("Application stopped by user.")
        except Exception as e:
            logger.exception("An unhandled exception occurred.")
        finally:
            self._cleanup()

    def _setup(self):
        """Initialize resources."""
        logger.info("Initializing CloneTrackerApp...")
        self.pose_estimator = PoseEstimator()
        self.visualizer = Visualizer()
        
        # Initialize Video Capture
        self.cap = cv2.VideoCapture(settings.CAMERA_INDEX)
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open video capture device (Index: {settings.CAMERA_INDEX})")
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, settings.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.FRAME_HEIGHT)
        
        self.start_time = time.time()
        self.running = True
        logger.info("Initialization complete. Starting main loop.")

    def _main_loop(self):
        prev_time = time.time()
        
        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame from camera. Exiting.")
                break

            current_time = time.time()
            time_elapsed = current_time - self.start_time
            
            # Flip the frame horizontally for a selfie-view display
            frame = cv2.flip(frame, 1)
            
            # Process Pose
            results = self.pose_estimator.process_frame(frame)
            
            if results.pose_landmarks:
                # 2D Overlay
                frame = self.visualizer.draw_overlay(frame, results.pose_landmarks, time_elapsed)
                
                # 3D Plot (Reduced frequency for performance)
                if self.frame_count % 6 == 0:
                     # Re-calc color for 3D plot
                    gradient_color = geometry.get_gradient_color(time_elapsed)
                    pulse = 0.8 + 0.2 * 1  # Simplified pulse
                    neon_color = tuple(int(c * pulse) for c in gradient_color)
                    self.visualizer.update_3d_plot(results.pose_landmarks, neon_color)
            else:
                self.visualizer.draw_scan_message(frame, time_elapsed)

            # FPS Calculation
            if self.frame_count % 30 == 0:
                fps = int(1.0 / (current_time - prev_time + 1e-6))
                self.current_fps = fps # Store to minimize jitter or just draw instant
            prev_time = current_time
            
            # Draw FPS (using last calculated or simple instant if moved locally)
            # For simplicity, let's just do instant calc for display or stash it
            self.visualizer.draw_fps(frame, getattr(self, 'current_fps', 0))

            cv2.imshow("CLONE TRACKER", frame)
            self.frame_count += 1

            if cv2.waitKey(1) & 0xFF == ord('q'):
                logger.info("Quit signal received.")
                self.running = False

    def _cleanup(self):
        """Release resources."""
        logger.info("Cleaning up resources...")
        if self.cap:
            self.cap.release()
        if self.pose_estimator:
            self.pose_estimator.close()
        if self.visualizer:
            self.visualizer.close()
        logger.info("Cleanup complete.")
