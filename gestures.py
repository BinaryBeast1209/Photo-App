
import cv2
import mediapipe as mp


class GestureDetector:

    def __init__(self):

        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

    def detect(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.hands.process(rgb)

        gesture = None

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                landmarks = hand_landmarks.landmark

                # Finger landmarks
                thumb_tip = landmarks[4]
                thumb_ip = landmarks[3]
                thumb_mcp = landmarks[2]

                index_tip = landmarks[8]
                index_pip = landmarks[6]

                middle_tip = landmarks[12]
                middle_pip = landmarks[10]

                ring_tip = landmarks[16]
                ring_pip = landmarks[14]

                pinky_tip = landmarks[20]
                pinky_pip = landmarks[18]

                # Detect extended fingers
                index = index_tip.y < index_pip.y
                middle = middle_tip.y < middle_pip.y
                ring = ring_tip.y < ring_pip.y
                pinky = pinky_tip.y < pinky_pip.y

                # Detect thumb extension
                thumb = (
                    abs(thumb_tip.x - thumb_mcp.x) > 0.08
                )

                # Gesture recognition
                if (
                    thumb
                    and not index
                    and not middle
                    and not ring
                    and not pinky
                    and thumb_tip.y < thumb_ip.y
                ):
                    gesture = "THUMBS UP"

                elif index and middle and ring and pinky:
                    gesture = "OPEN PALM"

                elif index and middle and not ring and not pinky:
                    gesture = "PEACE"

                elif index and not middle and not ring and not pinky:
                    gesture = "ONE FINGER"

                elif not index and not middle and not ring and not pinky:
                    gesture = "FIST"

                # Display gesture
                if gesture:
                    cv2.putText(
                        frame,
                        gesture,
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )

        return frame, gesture

    def release(self):
        self.hands.close()
