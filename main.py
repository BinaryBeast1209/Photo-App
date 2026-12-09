
import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk

from camera import Camera
from gestures import GestureDetector
from filters import apply_filter
from capture import save_photo


class GesturePhotoApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Gesture Photo Booth")
        self.root.geometry("1100x850")
        self.root.configure(bg="#202020")

        # Initialize camera and gesture detector
        try:
            self.camera = Camera()
            self.detector = GestureDetector()

        except Exception as e:
            messagebox.showerror("Camera Error", str(e))
            self.root.destroy()
            return

        self.filters = [
            "Original",
            "Grayscale",
            "Sepia",
            "Vintage",
            "Red Tint",
            "Blue Tint",
            "Blur",
            "Cartoon"
        ]

        self.filter_index = 0

        self.current_frame = None
        self.pending_photo = None

        self.previous_gesture = None

        # GUI heading
        title = tk.Label(
            root,
            text="GESTURE PHOTO BOOTH",
            font=("Arial", 24, "bold"),
            fg="white",
            bg="#202020"
        )

        title.pack(pady=15)

        # Camera preview
        self.video_label = tk.Label(
            root,
            bg="black"
        )

        self.video_label.pack(pady=10)

        # Current filter
        self.filter_label = tk.Label(
            root,
            text="Filter: Original",
            font=("Arial", 16, "bold"),
            fg="#00ffcc",
            bg="#202020"
        )

        self.filter_label.pack(pady=10)

        # Status
        self.status_label = tk.Label(
            root,
            text="Show your hand to control the camera",
            font=("Arial", 12),
            fg="white",
            bg="#202020"
        )

        self.status_label.pack(pady=5)

        # Buttons
        button_frame = tk.Frame(
            root,
            bg="#202020"
        )

        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="Previous Filter",
            command=self.previous_filter,
            width=16,
            bg="#444444",
            fg="white"
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            button_frame,
            text="Next Filter",
            command=self.next_filter,
            width=16,
            bg="#444444",
            fg="white"
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            button_frame,
            text="Capture Photo",
            command=self.capture_photo,
            width=16,
            bg="#007bff",
            fg="white"
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            button_frame,
            text="Save Photo",
            command=self.save_pending_photo,
            width=16,
            bg="#198754",
            fg="white"
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            button_frame,
            text="Reset Filter",
            command=self.reset_filter,
            width=16,
            bg="#dc3545",
            fg="white"
        ).grid(row=0, column=4, padx=5)

        # Instructions
        instructions = """
        GESTURE CONTROLS

        One Finger  - Next Filter
        Fist        - Previous Filter
        Peace Sign  - Capture Photo
        Open Palm   - Reset Filter
        Thumbs Up   - Save Captured Photo
        """

        tk.Label(
            root,
            text=instructions,
            font=("Consolas", 11),
            fg="white",
            bg="#303030",
            justify="left",
            padx=20,
            pady=10
        ).pack(pady=10)

        # Start camera loop
        self.running = True
        self.update_camera()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

    # Next filter
    def next_filter(self):

        self.filter_index = (
            self.filter_index + 1
        ) % len(self.filters)

        self.update_filter_label()

    # Previous filter
    def previous_filter(self):

        self.filter_index = (
            self.filter_index - 1
        ) % len(self.filters)

        self.update_filter_label()

    # Reset filter
    def reset_filter(self):

        self.filter_index = 0
        self.update_filter_label()

    # Update filter name
    def update_filter_label(self):

        self.filter_label.config(
            text="Filter: " + self.filters[self.filter_index]
        )

    # Capture photo
    def capture_photo(self):

        if self.current_frame is None:
            return

        self.pending_photo = self.current_frame.copy()

        self.status_label.config(
            text="Photo captured! Show thumbs up or click Save Photo."
        )

    # Save photo
    def save_pending_photo(self):

        if self.pending_photo is None:
            self.status_label.config(
                text="Capture a photo first!"
            )
            return

        path = save_photo(self.pending_photo)

        if path:

            self.status_label.config(
                text="Photo saved: " + path
            )

            self.pending_photo = None

        else:

            self.status_label.config(
                text="Unable to save photo!"
            )

    # Live camera
    def update_camera(self):

        if not self.running:
            return

        frame = self.camera.read()

        if frame is not None:

            frame, gesture = self.detector.detect(frame)

            # Trigger only when gesture changes
            if gesture != self.previous_gesture:

                if gesture == "ONE FINGER":
                    self.next_filter()

                elif gesture == "FIST":
                    self.previous_filter()

                elif gesture == "PEACE":
                    self.capture_photo()

                elif gesture == "OPEN PALM":
                    self.reset_filter()

                elif gesture == "THUMBS UP":
                    self.save_pending_photo()

                if gesture:
                    self.status_label.config(
                        text="Gesture detected: " + gesture
                    )

            self.previous_gesture = gesture

            # Apply selected filter
            filter_name = self.filters[self.filter_index]

            filtered_frame = apply_filter(
                frame,
                filter_name
            )

            self.current_frame = filtered_frame.copy()

            # Convert BGR to RGB
            rgb = cv2.cvtColor(
                filtered_frame,
                cv2.COLOR_BGR2RGB
            )

            # Resize for GUI
            rgb = cv2.resize(rgb, (900, 500))

            image = Image.fromarray(rgb)

            photo = ImageTk.PhotoImage(image=image)

            self.video_label.config(image=photo)
            self.video_label.image = photo

            self.update_filter_label()

        self.root.after(10, self.update_camera)

    # Close application
    def close_app(self):

        self.running = False

        self.camera.release()
        self.detector.release()

        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = GesturePhotoApp(root)

    root.mainloop()
