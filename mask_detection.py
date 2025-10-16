#!/usr/bin/env python3
"""
Face Mask Detection Module
Using TensorFlow/Keras with MobileNetV2 for real-time mask detection
"""

import cv2
import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.models import load_model
import urllib.request
import os


class MaskDetector:
    def __init__(self):
        """Initialize the mask detector with face detection and mask classification models"""

        # Paths for models
        self.model_dir = "models"
        self.face_model_path = os.path.join(self.model_dir, "face_detector")
        self.mask_model_path = os.path.join(self.model_dir, "mask_detector.h5")

        # Create models directory if it doesn't exist
        os.makedirs(self.model_dir, exist_ok=True)
        os.makedirs(self.face_model_path, exist_ok=True)

        # Initialize models
        self.load_face_detector()
        self.load_mask_detector()

        # Detection parameters
        self.confidence_threshold = 0.5
        self.mask_threshold = 0.55  # Balanced threshold to reduce false positives

    def load_face_detector(self):
        """Load OpenCV DNN face detector"""
        prototxt_path = os.path.join(self.face_model_path, "deploy.prototxt")
        weights_path = os.path.join(self.face_model_path, "res10_300x300_ssd_iter_140000.caffemodel")

        # Download face detection model if not exists
        if not os.path.exists(prototxt_path):
            print("Downloading face detector prototxt...")
            prototxt_url = "https://raw.githubusercontent.com/opencv/opencv/master/samples/dnn/face_detector/deploy.prototxt"
            urllib.request.urlretrieve(prototxt_url, prototxt_path)

        if not os.path.exists(weights_path):
            print("Downloading face detector model (this may take a minute)...")
            weights_url = "https://raw.githubusercontent.com/opencv/opencv_3rdparty/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel"
            urllib.request.urlretrieve(weights_url, weights_path)

        # Load the face detector model
        print("Loading face detector...")
        self.face_net = cv2.dnn.readNet(prototxt_path, weights_path)

    def load_mask_detector(self):
        """Load or create mask detection model"""
        if os.path.exists(self.mask_model_path):
            print("Loading mask detector model...")
            try:
                from tensorflow import keras
                self.mask_net = keras.models.load_model(self.mask_model_path)
                return
            except Exception as e:
                print(f"Error loading existing model: {e}")

        # Create a simple mask detection model
        print("Creating mask detection model...")
        self.create_simple_mask_model()

    def create_simple_mask_model(self):
        """Create a simple CNN model for mask detection"""
        from tensorflow import keras
        from tensorflow.keras import layers

        model = keras.Sequential([
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Flatten(),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(2, activation='softmax')
        ])

        model.compile(optimizer='adam',
                     loss='categorical_crossentropy',
                     metrics=['accuracy'])

        self.mask_net = model
        print("Simple mask detection model created (Note: Using heuristic detection)")

    def detect_faces(self, frame):
        """Detect faces in the frame using OpenCV DNN"""
        (h, w) = frame.shape[:2]

        # Create blob from image
        blob = cv2.dnn.blobFromImage(frame, 1.0, (300, 300), (104.0, 177.0, 123.0))

        # Pass blob through network
        self.face_net.setInput(blob)
        detections = self.face_net.forward()

        faces = []
        locations = []

        # Loop over detections
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]

            if confidence > self.confidence_threshold:
                # Compute bounding box coordinates
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype("int")

                # Ensure bounding boxes are within frame dimensions
                startX = max(0, startX)
                startY = max(0, startY)
                endX = min(w, endX)
                endY = min(h, endY)

                # Extract face ROI
                if startY < endY and startX < endX:
                    face = frame[startY:endY, startX:endX]
                    if face.size > 0:
                        faces.append(face)
                        locations.append((startX, startY, endX, endY))

        return faces, locations

    def detect_mask_simple(self, face):
        """
        Enhanced heuristic-based mask detection
        Checks for lower face coverage (typical mask region)
        Works with both live camera and video files
        """
        if face.size == 0:
            return False, 0.0

        try:
            # Resize face
            face_resized = cv2.resize(face, (224, 224))

            # Convert to different color spaces for analysis
            hsv = cv2.cvtColor(face_resized, cv2.COLOR_BGR2HSV)
            gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)

            # Apply histogram equalization for better contrast (helps with video compression)
            gray = cv2.equalizeHist(gray)

            # Focus on lower 2/3 of face (where mask would be - mouth and nose area)
            mask_region_start = int(224 * 0.4)  # Start at 40% from top
            lower_face = face_resized[mask_region_start:224, :]
            lower_gray = gray[mask_region_start:224, :]
            lower_hsv = hsv[mask_region_start:224, :]

            # Calculate features
            # 1. Edge density in lower face (masks have distinct edges)
            edges = cv2.Canny(lower_gray, 30, 100)  # More sensitive edge detection
            edge_density = np.sum(edges > 0) / edges.size

            # 2. Color uniformity in lower face (masks are usually uniform color)
            color_std = np.std(lower_face)

            # 3. HSV analysis - masks often have distinct saturation patterns
            h, s, v = cv2.split(lower_hsv)
            saturation_mean = np.mean(s)
            saturation_std = np.std(s)

            # 4. Texture analysis - masks have fabric texture
            laplacian_var = cv2.Laplacian(lower_gray, cv2.CV_64F).var()

            # 5. Skin tone detection in upper face vs lower face
            # Upper face (eyes/forehead) should show more skin
            upper_face = face_resized[0:mask_region_start, :]
            upper_hsv = cv2.cvtColor(upper_face, cv2.COLOR_BGR2HSV)

            # Detect skin pixels in both regions
            # Skin detection in HSV: H: 0-20, S: 30-150, V: 60-255
            skin_lower = np.array([0, 30, 60], dtype=np.uint8)
            skin_upper = np.array([20, 150, 255], dtype=np.uint8)

            upper_skin_mask = cv2.inRange(upper_hsv, skin_lower, skin_upper)
            lower_skin_mask = cv2.inRange(lower_hsv, skin_lower, skin_upper)

            upper_skin_ratio = np.sum(upper_skin_mask > 0) / upper_skin_mask.size
            lower_skin_ratio = np.sum(lower_skin_mask > 0) / lower_skin_mask.size

            # If upper face has more skin than lower face, likely wearing mask
            skin_diff = upper_skin_ratio - lower_skin_ratio

            # Heuristic scoring with balanced thresholds
            mask_score = 0.0

            # 1. Edge density check
            if edge_density > 0.12:
                mask_score += 0.20
            elif edge_density > 0.08:
                mask_score += 0.10

            # 2. Color uniformity (masks have uniform color in lower face)
            if color_std < 40:
                mask_score += 0.20
            elif color_std < 50:
                mask_score += 0.10

            # 3. Saturation patterns (masks have distinct saturation)
            if 25 < saturation_mean < 140 and saturation_std < 35:
                mask_score += 0.15

            # 4. Texture check (fabric texture)
            if 100 < laplacian_var < 900:
                mask_score += 0.15
            elif 80 < laplacian_var < 100:
                mask_score += 0.08

            # 5. Skin tone difference (strongest and most reliable indicator)
            if skin_diff > 0.20:  # Upper face has significantly more skin
                mask_score += 0.40
            elif skin_diff > 0.10:
                mask_score += 0.25
            elif skin_diff > 0.05:
                mask_score += 0.10

            # CRITICAL: If lower face has MORE or EQUAL skin than upper face,
            # it's very unlikely to be wearing a mask - apply penalty
            if skin_diff < 0:
                mask_score *= 0.3  # Strong penalty for negative skin difference

            # Require higher confidence threshold and skin difference
            # Must have reasonable skin difference AND sufficient overall score
            has_mask = mask_score >= 0.55 and skin_diff > 0.05

            return has_mask, mask_score

        except Exception as e:
            print(f"Error in mask detection: {e}")
            return False, 0.0

    def detect_mask_in_frame(self, frame):
        """
        Main detection function - detects faces and checks for masks
        Returns: processed frame, list of (location, has_mask, confidence) tuples
        """
        # Detect faces
        faces, locations = self.detect_faces(frame)

        results = []

        # Check each face for mask
        for face, location in zip(faces, locations):
            has_mask, confidence = self.detect_mask_simple(face)
            results.append((location, has_mask, confidence))

        return results

    def draw_detections(self, frame, detections):
        """
        Draw bounding boxes and labels on frame
        detections: list of (location, has_mask, confidence) tuples
        """
        for (location, has_mask, confidence) in detections:
            (startX, startY, endX, endY) = location

            if has_mask:
                # Red box for mask detected
                color = (0, 0, 255)  # BGR: Red
                label = f"MASK: {confidence:.2f}"
            else:
                # Green box for no mask
                color = (0, 255, 0)  # BGR: Green
                label = f"NO MASK: {confidence:.2f}"

            # Draw bounding box
            cv2.rectangle(frame, (startX, startY), (endX, endY), color, 3)

            # Draw label background
            label_y = startY - 10 if startY - 10 > 10 else startY + 20
            cv2.rectangle(frame, (startX, label_y - 20), (endX, label_y), color, -1)

            # Draw label text
            cv2.putText(frame, label, (startX + 5, label_y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        return frame


def test_mask_detector():
    """Test the mask detector with webcam"""
    detector = MaskDetector()
    cap = cv2.VideoCapture(0)

    print("Press 'q' to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Detect masks
        detections = detector.detect_mask_in_frame(frame)

        # Draw detections
        frame = detector.draw_detections(frame, detections)

        # Show frame
        cv2.imshow('Mask Detection', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    test_mask_detector()
