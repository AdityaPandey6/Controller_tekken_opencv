import cv2
import mediapipe as mp
import time
import pyautogui


pyautogui.PAUSE = 0.01
pyautogui.FAILSAFE = True   # Move mouse to top-left to emergency stop


CAM_INDEX = 2

FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30

cap = cv2.VideoCapture(CAM_INDEX)

cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_FPS, FPS)


mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

mp_draw = mp.solutions.drawing_utils


last_punch = 0
last_kick = 0
last_move = 0

PUNCH_CD = 1.2
KICK_CD = 1.2
MOVE_CD = 0.25


PUNCH_KEY = "j"
KICK_KEY = "k"
BLOCK_KEY = "i"

MOVE_LEFT_KEY = "a"
MOVE_RIGHT_KEY = "d"


print("\n=== TEKKEN AI MOTION CONTROL ACTIVE ===")
print("RIGHT HAND UP  -> PUNCH")
print("LEFT HAND UP   -> KICK")
print("BOTH HANDS UP  -> BLOCK")
print("LEAN LEFT/RIGHT -> MOVE")
print("Press Q to quit\n")

while True:

    ret, frame = cap.read()

    if not ret:
        print("Frame skipped...")
        continue

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = pose.process(rgb)

    action_text = "IDLE"
    current_time = time.time()

    if results.pose_landmarks:

        lm = results.pose_landmarks.landmark

        # Landmarks
        rw = lm[16]   # right wrist
        rs = lm[12]   # right shoulder
        lw = lm[15]   # left wrist
        ls = lm[11]   # left shoulder


        if rw.y < rs.y and lw.y < ls.y:

            pyautogui.keyDown(BLOCK_KEY)
            action_text = "BLOCK"

        else:

            pyautogui.keyUp(BLOCK_KEY)


            if rw.y < rs.y and current_time - last_punch > PUNCH_CD:

                pyautogui.keyDown(PUNCH_KEY)
                time.sleep(0.05)
                pyautogui.keyUp(PUNCH_KEY)

                action_text = "PUNCH"
                last_punch = current_time


            elif lw.y < ls.y and current_time - last_kick > KICK_CD:

                pyautogui.keyDown(KICK_KEY)
                time.sleep(0.05)
                pyautogui.keyUp(KICK_KEY)

                action_text = "KICK"
                last_kick = current_time


        center_x = (rs.x + ls.x) / 2

        if current_time - last_move > MOVE_CD:

            if center_x < 0.45:

                pyautogui.keyDown(MOVE_LEFT_KEY)
                pyautogui.keyUp(MOVE_RIGHT_KEY)

                action_text = "MOVE LEFT"
                last_move = current_time

            elif center_x > 0.55:

                pyautogui.keyDown(MOVE_RIGHT_KEY)
                pyautogui.keyUp(MOVE_LEFT_KEY)

                action_text = "MOVE RIGHT"
                last_move = current_time

            else:

                pyautogui.keyUp(MOVE_LEFT_KEY)
                pyautogui.keyUp(MOVE_RIGHT_KEY)


        mp_draw.draw_landmarks(
            frame,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )


    cv2.putText(
        frame,
        action_text,
        (30, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Tekken AI Motion Controller", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()
