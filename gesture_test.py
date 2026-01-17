import cv2
import mediapipe as mp
import time

cam_index = 2
frame_width = 640
frame_height = 480
frame_rate = 30

cap = cv2.VideoCapture(cam_index)

cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
cap.set(cv2.CAP_PROP_FPS, frame_rate)

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

mp_drawing = mp.solutions.drawing_utils

last_punch_time = 0
punch_cooldown = 1.0  # seconds

while True:

    ret, frame = cap.read()

    if not ret:
        print("Frame skipped...")
        continue

    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = pose.process(frame_rgb)

    if result.pose_landmarks:

        landmarks = result.pose_landmarks.landmark

        right_wrist = landmarks[16]
        right_shoulder = landmarks[12]

        wrist_y = right_wrist.y
        shoulder_y = right_shoulder.y

        current_time = time.time()

        if wrist_y < shoulder_y and current_time - last_punch_time > punch_cooldown:
            print("👊 Punch detected!")
            last_punch_time = current_time

        mp_drawing.draw_landmarks(
            frame,
            result.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

    cv2.imshow("Gesture Test", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup AFTER loop ends
cap.release()
cv2.destroyAllWindows()
