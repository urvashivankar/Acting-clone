import cv2
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from typing import List, Tuple, Optional

from src.acting_clone.config import settings
from src.acting_clone.utils import geometry

class Visualizer:
    def __init__(self):
        # 3D Plot Setup
        self.fig = plt.figure(figsize=(8, 6))
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_facecolor('black')
        plt.ion()
        
        self.trail_points: List[List[Tuple[int, int]]] = []

    def draw_smooth_line(self, img, pt1, pt2, color, thickness):
        cv2.line(img, pt1, pt2, color, thickness)
        # Glow effect
        cv2.line(img, pt1, pt2, tuple(c//2 for c in color), thickness+2)

    def draw_smooth_circle(self, img, center, radius, color):
        cv2.circle(img, center, radius, color, -1)
        # Inner white dot
        cv2.circle(img, center, radius//2, (255, 255, 255), -1)

    def draw_overlay(self, frame: np.ndarray, landmarks, time_elapsed: float) -> np.ndarray:
        """
        Draws the skeletal overlay and effects on the frame.
        """
        height, width, _ = frame.shape
        glow_layer = np.zeros_like(frame, dtype=np.uint8)
        
        # Calculate color based on time
        gradient_color = geometry.get_gradient_color(time_elapsed)
        pulse = 0.8 + 0.2 * np.sin(time_elapsed * 6)
        neon_color = tuple(int(c * pulse) for c in gradient_color)
        
        # Calculate Landmarks
        # Mirroring: (1 - x)
        clone_landmarks_2d = [(int((1 - lm.x) * width), int(lm.y * height)) 
                              for lm in landmarks.landmark]
        
        # Draw Connections
        for i, j in settings.POSE_CONNECTIONS:
            if i < len(clone_landmarks_2d) and j < len(clone_landmarks_2d):
                p1 = clone_landmarks_2d[i]
                p2 = clone_landmarks_2d[j]
                self.draw_smooth_line(glow_layer, p1, p2, neon_color, 6)
        
        # Draw Joints and store for trails
        current_joints = []
        for x, y in clone_landmarks_2d:
            if 0 <= x < width and 0 <= y < height:
                current_joints.append((x, y))
                self.draw_smooth_circle(glow_layer, (x, y), 8, neon_color)

        # Trails
        self.trail_points.append(current_joints)
        if len(self.trail_points) > settings.MAX_TRAIL_LENGTH:
            self.trail_points.pop(0)

        for t_idx, trail_frame in enumerate(self.trail_points[:-1]):
            trail_alpha = (t_idx / len(self.trail_points)) * 0.4
            trail_color = tuple(int(c * trail_alpha) for c in neon_color)
            for x, y in trail_frame:
                 cv2.circle(glow_layer, (x, y), 3, trail_color, -1)

        # Blend
        return cv2.addWeighted(frame, 0.7, glow_layer, 0.6, 0)
    
    def draw_scan_message(self, frame: np.ndarray, time_elapsed: float) -> np.ndarray:
        height, width, _ = frame.shape
        text = "SCANNING..."
        font_scale = 1.0
        thickness = 2
        
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
        text_x = (width - text_size[0]) // 2
        text_y = (height + text_size[1]) // 2
        
        color = geometry.get_gradient_color(time_elapsed * 2)
        cv2.putText(frame, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   font_scale, color, thickness)
        return frame

    def draw_fps(self, frame, fps):
        cv2.putText(frame, f"FPS: {fps}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    def update_3d_plot(self, landmarks, neon_color):
        self.ax.clear()
        self.ax.set_xlim([-1, 1])
        self.ax.set_ylim([-1, 1])
        self.ax.set_zlim([-1, 1])
        self.ax.set_facecolor('black')
        self.ax.set_title("3D Clone", color='cyan', fontsize=12)
        self.ax.grid(False)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_zticks([])
        
        # Convert landmarks to 3D points
        # Mirror x-axis for cloning effect: 1 - x
        points_3d = [(1 - lm.x, lm.y, lm.z) for lm in landmarks.landmark]
        
        line_color = tuple(c/255 for c in neon_color)
        
        for i, j in settings.POSE_CONNECTIONS:
            if i < len(points_3d) and j < len(points_3d):
                p1 = points_3d[i]
                p2 = points_3d[j]
                self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], 
                             color=line_color, linewidth=3, alpha=0.8)
        
        xs, ys, zs = zip(*points_3d)
        self.ax.scatter(xs, ys, zs, c=[line_color], s=50, alpha=0.8)
        
        plt.draw()
        plt.pause(0.001)

    def close(self):
        plt.close(self.fig)
        plt.ioff()
        cv2.destroyAllWindows()
