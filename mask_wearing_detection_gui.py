#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人脸口罩检测与警报系统
实时口罩检测图形用户界面应用
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import threading
import time
from PIL import Image, ImageTk
from mask_detection import MaskDetector
import pygame
import os
import sys
import platform


class MaskDetectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("人脸口罩检测系统")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')

        # Initialize mask detector
        print("正在初始化口罩检测器...")
        self.detector = MaskDetector()
        print("口罩检测器初始化成功！")

        # State variables
        self.webcam_active = False
        self.cap = None
        self.mask_count = 0
        self.monitoring_active = False

        # Initialize pygame for sound
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
        except pygame.error:
            # Fallback for audio issues
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=1024)

        # Setup GUI
        self.setup_gui()

    def get_system_font(self):
        """Get appropriate font for the system"""
        system = platform.system()
        if system == "Windows":
            return "Arial"
        elif system == "Darwin":  # macOS
            return "Helvetica"
        else:  # Linux
            return "DejaVu Sans"

    def setup_gui(self):
        """Create the main GUI layout"""

        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill='x', padx=10, pady=5)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="人脸口罩检测系统",
                              font=(self.get_system_font(), 24, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(expand=True)

        # Main content area
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # Left panel - Controls
        control_frame = tk.LabelFrame(main_frame, text="控制面板", font=(self.get_system_font(), 14, 'bold'),
                                     bg='#f0f0f0', padx=10, pady=10)
        control_frame.pack(side='left', fill='y', padx=(0, 10))

        # Upload Video Button
        self.upload_btn = tk.Button(control_frame, text="上传视频",
                                   font=(self.get_system_font(), 12, 'bold'), bg='#3498db', fg='white',
                                   width=20, height=2, command=self.upload_video)
        self.upload_btn.pack(pady=5)

        # Start Webcam Button
        self.webcam_btn = tk.Button(control_frame, text="启动摄像头",
                                   font=(self.get_system_font(), 12, 'bold'), bg='#27ae60', fg='white',
                                   width=20, height=2, command=self.toggle_webcam)
        self.webcam_btn.pack(pady=5)

        # Stop Button
        self.stop_btn = tk.Button(control_frame, text="停止",
                                 font=(self.get_system_font(), 12, 'bold'), bg='#e74c3c', fg='white',
                                 width=20, height=2, command=self.stop_monitoring)
        self.stop_btn.pack(pady=5)

        # Separator
        separator = ttk.Separator(control_frame, orient='horizontal')
        separator.pack(fill='x', pady=10)

        # Mask Detection Counter
        counter_frame = tk.Frame(control_frame, bg='#f0f0f0')
        counter_frame.pack(pady=10)

        tk.Label(counter_frame, text="检测到的口罩数:", font=(self.get_system_font(), 12, 'bold'),
                bg='#f0f0f0').pack()

        self.mask_counter_label = tk.Label(counter_frame, text="0",
                                          font=('Arial', 32, 'bold'), fg='#e74c3c',
                                          bg='#f0f0f0')
        self.mask_counter_label.pack()

        # Status Indicator
        status_frame = tk.Frame(control_frame, bg='#f0f0f0')
        status_frame.pack(pady=10)

        tk.Label(status_frame, text="状态:", font=(self.get_system_font(), 12, 'bold'),
                bg='#f0f0f0').pack()

        self.status_label = tk.Label(status_frame, text="就绪",
                                    font=(self.get_system_font(), 14, 'bold'), fg='#27ae60',
                                    bg='#f0f0f0')
        self.status_label.pack()

        # Right panel - Video display and results
        right_frame = tk.Frame(main_frame, bg='#f0f0f0')
        right_frame.pack(side='right', fill='both', expand=True)

        # Video display
        video_frame = tk.LabelFrame(right_frame, text="视频画面",
                                   font=(self.get_system_font(), 14, 'bold'), bg='#f0f0f0')
        video_frame.pack(fill='both', expand=True, pady=(0, 10))

        self.video_label = tk.Label(video_frame, text="无视频信号",
                                   font=(self.get_system_font(), 16), bg='black', fg='white')
        self.video_label.pack(fill='both', expand=True, padx=10, pady=10)

        # Results frame
        results_frame = tk.LabelFrame(right_frame, text="检测结果",
                                     font=(self.get_system_font(), 14, 'bold'), bg='#f0f0f0')
        results_frame.pack(fill='x')

        # Alert display
        self.alert_frame = tk.Frame(results_frame, bg='#f0f0f0')
        self.alert_frame.pack(fill='x', padx=10, pady=5)

        self.alert_label = tk.Label(self.alert_frame, text="系统就绪",
                                   font=(self.get_system_font(), 16, 'bold'), bg='#f0f0f0', fg='#27ae60')
        self.alert_label.pack()

        # Results text area
        self.results_text = tk.Text(results_frame, height=8, font=(self.get_system_font(), 10),
                                   bg='white', fg='black')
        self.results_text.pack(fill='x', padx=10, pady=5)

        # Add initial message
        self.add_result("系统初始化完成，准备进行口罩检测。")

    def upload_video(self):
        """Handle video file upload"""
        file_path = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi *.mov *.mkv"), ("所有文件", "*.*")]
        )

        if file_path:
            self.add_result(f"已上传视频: {os.path.basename(file_path)}")
            self.process_video_file(file_path)

    def process_video_file(self, video_path):
        """Process uploaded video file"""
        def process():
            self.status_label.config(text="正在处理视频...", fg='#f39c12')
            self.monitoring_active = True

            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                self.add_result("错误: 无法打开视频文件")
                return

            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            frame_delay = 1.0 / min(fps, 15)  # Limit to max 15 FPS for display

            frame_count = 0
            while cap.isOpened() and self.monitoring_active:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1
                # Skip frames to reduce processing load
                if frame_count % 2 != 0:  # Process every other frame
                    continue

                try:
                    # Process frame for mask detection
                    processed_frame, mask_detected = self.process_frame(frame.copy())

                    if mask_detected:
                        self.handle_mask_detection()

                    # Display frame
                    self.display_frame(processed_frame)

                    # Control playback speed
                    time.sleep(frame_delay)

                except Exception as e:
                    print(f"Frame processing error: {e}")
                    continue

            cap.release()
            self.status_label.config(text="视频处理完成", fg='#27ae60')
            self.add_result("视频处理完成。")

        threading.Thread(target=process, daemon=True).start()

    def toggle_webcam(self):
        """Start/stop webcam monitoring"""
        if not self.webcam_active:
            self.start_webcam()
        else:
            self.stop_webcam()

    def start_webcam(self):
        """Start webcam feed"""
        # Linux/cross-platform camera initialization
        camera_index = 0
        if platform.system() == "Windows":
            # Try DirectShow backend for Windows
            self.cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(camera_index)

        # Fallback to default if DirectShow fails
        if not self.cap.isOpened() and platform.system() == "Windows":
            self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            messagebox.showerror("错误", "无法打开摄像头！\n请检查摄像头是否正确连接且未被其他应用程序占用。")
            return

        self.webcam_active = True
        self.monitoring_active = True
        self.webcam_btn.config(text="停止摄像头", bg='#e74c3c')
        self.status_label.config(text="监控中", fg='#e74c3c')
        self.add_result("摄像头监控已启动。")

        # Start webcam thread
        self.webcam_thread = threading.Thread(target=self.webcam_loop, daemon=True)
        self.webcam_thread.start()

    def stop_webcam(self):
        """Stop webcam feed"""
        self.webcam_active = False
        self.monitoring_active = False

        if self.cap:
            self.cap.release()

        self.webcam_btn.config(text="启动摄像头", bg='#27ae60')
        self.status_label.config(text="就绪", fg='#27ae60')
        self.video_label.config(image='', text="无视频信号")
        self.add_result("摄像头监控已停止。")

    def webcam_loop(self):
        """Main webcam processing loop"""
        while self.webcam_active and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                continue

            # Process frame for mask detection
            processed_frame, mask_detected = self.process_frame(frame)

            if mask_detected:
                self.handle_mask_detection()

            # Display frame
            self.display_frame(processed_frame)

            time.sleep(0.05)  # ~20 FPS for better stability

    def process_frame(self, frame):
        """Process a single frame for mask detection"""
        try:
            # Ensure frame is valid
            if frame is None or frame.size == 0:
                return frame, False

            # Resize frame for consistent processing
            height, width = frame.shape[:2]
            if width > 640:  # Resize large frames for better performance
                scale = 640 / width
                new_width = 640
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))

            # Detect masks in frame
            detections = self.detector.detect_mask_in_frame(frame)

            # Draw detections on frame
            frame = self.detector.draw_detections(frame, detections)

            # Check if any mask was detected
            mask_detected = any(has_mask for (_, has_mask, _) in detections)

            # Add status text (use English for OpenCV display as it has better font support)
            if mask_detected:
                cv2.putText(frame, "MASK DETECTED!", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            else:
                cv2.putText(frame, "Monitoring...", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Show detection count
            detection_text = f"People: {len(detections)} | Masks: {sum(1 for _, has_mask, _ in detections if has_mask)}"
            cv2.putText(frame, detection_text, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            return frame, mask_detected

        except Exception as e:
            print(f"Error in process_frame: {e}")
            return frame, False

    def handle_mask_detection(self):
        """Handle when a mask is detected"""
        # Only increment if this is a new detection (not already detected in last 2 seconds)
        if not hasattr(self, 'last_mask_time') or (time.time() - self.last_mask_time) > 2:
            self.mask_count += 1
            self.mask_counter_label.config(text=str(self.mask_count))
            self.last_mask_time = time.time()

            # Update alert
            self.alert_label.config(text="检测到口罩！",
                                   fg='white', bg='#e74c3c')
            self.alert_frame.config(bg='#e74c3c')

            # Add to results
            timestamp = time.strftime("%H:%M:%S")
            self.add_result(f"[{timestamp}] 检测到口罩！警报 #{self.mask_count}")

            # Play alarm sound
            self.play_alarm()

            # Reset alert after 2 seconds
            self.root.after(2000, self.reset_alert)

    def reset_alert(self):
        """Reset the alert display"""
        self.alert_label.config(text="监控中", fg='#27ae60', bg='#f0f0f0')
        self.alert_frame.config(bg='#f0f0f0')

    def play_alarm(self):
        """Play alarm sound"""
        try:
            # Create a simple beep sound
            pygame.mixer.init()

            # Generate beep sound programmatically
            import numpy as np
            sample_rate = 22050
            duration = 0.5
            frequency = 1000

            frames = int(duration * sample_rate)
            arr = np.zeros(frames)

            for i in range(frames):
                arr[i] = np.sin(2 * np.pi * frequency * i / sample_rate)

            # Convert to 16-bit integers
            arr = (arr * 32767).astype(np.int16)

            # Create stereo array
            stereo_arr = np.zeros((frames, 2), dtype=np.int16)
            stereo_arr[:, 0] = arr
            stereo_arr[:, 1] = arr

            sound = pygame.sndarray.make_sound(stereo_arr)
            sound.play()

        except Exception as e:
            print(f"Could not play alarm sound: {e}")

    def display_frame(self, frame):
        """Display frame in the GUI"""
        try:
            # Resize frame for display
            height, width = frame.shape[:2]
            max_width = 800  # Increased max width
            max_height = 600  # Increased max height

            # Calculate scaling factor
            scale = min(max_width/width, max_height/height)
            new_width = int(width * scale)
            new_height = int(height * scale)

            # Ensure minimum size
            if new_width < 320:
                new_width = 320
                new_height = int(height * (320/width))
            if new_height < 240:
                new_height = 240
                new_width = int(width * (240/height))

            frame_resized = cv2.resize(frame, (new_width, new_height))

            # Convert to RGB and then to PhotoImage
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_tk = ImageTk.PhotoImage(frame_pil)

            # Update the label
            self.video_label.config(image=frame_tk, text="")
            self.video_label.image = frame_tk  # Keep a reference

        except Exception as e:
            print(f"Error displaying frame: {e}")
            # Show error in video area
            self.video_label.config(text=f"Display error: {e}", image="")

    def stop_monitoring(self):
        """Stop all monitoring activities"""
        self.monitoring_active = False
        self.stop_webcam()
        self.add_result("所有监控已停止。")

    def add_result(self, message):
        """Add a message to the results text area"""
        timestamp = time.strftime("%H:%M:%S")
        self.results_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.results_text.see(tk.END)

    def on_closing(self):
        """Handle application closing"""
        self.stop_monitoring()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = MaskDetectionGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
