import cv2
import mediapipe as mp
import config
import math
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_pose = mp.solutions.pose
mp_hand = mp.solutions.hands
detection_confidence=  config.MIN_DETECTION_CONFIDENCE


class CAMERA:
    ARM_LANDMARKS = {
    mp_pose.PoseLandmark.LEFT_SHOULDER,
    mp_pose.PoseLandmark.LEFT_ELBOW,
    mp_pose.PoseLandmark.LEFT_WRIST,
    }

    ARM_CONNECTIONS = {
    (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW),
    (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST),
}

    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Camera could not be opened")
        self.pose = mp.solutions.pose.Pose(
        model_complexity=config.MODEL_COMPLEXITY,
        min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        ) 
        self.hand = mp.solutions.hands.Hands(
        max_num_hands=config.MAX_NUM_HANDS,
        min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE)
        self.hand_landmarks = None
        return

    def read(self):
        success,frame = self.cap.read()
        if not success:
            return None
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        self.h, self.w, _ = frame.shape

        pose_results = self.pose.process(rgb)
        hand_results = self.hand.process(rgb)
        print("    Read complete")
#        return frame, pose_results.pose_landmarks, hand_results.multi_hand_landmarks
        return (frame,
                pose_results.pose_landmarks,
                pose_results.pose_world_landmarks, 
                hand_results.multi_hand_landmarks)
    
    def draw_arm_skeleton(self, image, pose_landmarks):
        if not pose_landmarks:
            return False
        points = {}
        for lm_id in self.ARM_LANDMARKS:
            lm = pose_landmarks.landmark[lm_id]
            if lm.visibility > 0.5:
                x, y = int(lm.x * self.w), int(lm.y * self.h)
                points[lm_id] = (x, y)
                cv2.circle(image, (x, y), 7, (0, 255, 255), -1)
                cv2.circle(image, (x, y), 9, (0, 0, 0), 2)

        for a, b in self.ARM_CONNECTIONS:
            if a in points and b in points:
                cv2.line(image, points[a], points[b], (0, 255, 255), 3)   
        print("    draw arm complete")
        return len(points) == len(self.ARM_LANDMARKS)
    
    def draw_hand_skeleton(self, frame, hand_landmarks_list):
        self.hand_landmarks = None   
        if not hand_landmarks_list:
             return False
        for self.hand_landmarks in hand_landmarks_list:
            mp_drawing.draw_landmarks(
                frame,
                self.hand_landmarks,
                mp_hand.HAND_CONNECTIONS,
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style()
            )
        print("    draw hand complete")
        return True

    def target(self,world_landmarks):
        if not world_landmarks:
            return None
        sh = world_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]
        wr = world_landmarks.landmark[mp_pose.PoseLandmark.LEFT_WRIST]
        if sh.visibility < detection_confidence or wr.visibility < detection_confidence:
            return None
        target = (wr.x - sh.x, wr.y - sh.y, wr.z - sh.z)   # meters, shoulder = origin
        print("    target complete")
        return target

    def hand_check(self):
        lm = self.hand_landmarks.landmark
        H = mp_hand.HandLandmark

        def pt(l):                                   # pixel-scale 3D point
            return (l.x * self.w, l.y * self.h, l.z * self.w)

        palm = math.dist(pt(lm[H.WRIST]), pt(lm[H.MIDDLE_FINGER_MCP]))
        gap = math.dist(pt(lm[H.THUMB_TIP]), pt(lm[H.PINKY_MCP]))
        if palm == 0:
            return False
        return gap / palm <= config.HAND_RATIO

    def quit_check(self):
        if cv2.waitKey(5) & 0xFF == ord('q'):
            return True
        return False    

    def close(self):
        self.cap.release()
        self.pose.close()
        self.hand.close()
        cv2.destroyAllWindows()
        return
    