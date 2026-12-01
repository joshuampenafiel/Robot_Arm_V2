import communications
import kinematics
import camera
import cv2
import config
cam = camera.CAMERA()
serial = communications.ARDUINO()
kin = kinematics.KINEMATICS()

# Loop begins
while 1:

# CAMERA OBSERVE  

    result = cam.read()
    if result is None:
        print("no camera")
        if cam.quit_check():
            break
        continue
    frame, arm_landmarks,world_landmarks,hand_landmarks = result

# Draw DATA POINTS 
#    print("DRAW DATA POINTS")
    arm_in_frame = cam.draw_arm_skeleton(frame,arm_landmarks)
    hand_in_frame = cam.draw_hand_skeleton(frame,hand_landmarks)
    cv2.imshow("frame", frame)   
    target = cam.target(world_landmarks)


# Hand Check
#    print("HAND CHECK")
    hand_check = False
    
    if hand_in_frame == True:
#        print("    hand in frame")
        hand_check = cam.hand_check()

# INVERSE KINEMATICS
#    print("INVERSE KINEMATICS")
    if target is not None:
        target = kin.scale(target)
        IK_check = kin.IK_check(target)
        if arm_in_frame == True:
            if  IK_check == True:
                q1,q2,q3 = kin.IK()
                d1 = -kin.to_servo(q1, config.SERVO_OFFSETS[0], config.SERVO_DIRECTIONS[0])
                d2 = -kin.to_servo(q2, config.SERVO_OFFSETS[1], config.SERVO_DIRECTIONS[1])
                d3 = -kin.to_servo(q3, config.SERVO_OFFSETS[2], config.SERVO_DIRECTIONS[2])
                if kin.check() == True:
#                    print("The d values are ",d1,d2,d3)
                    if(hand_check):
                        claw = config.CLAW_OPEN
                    claw = config.CLAW_CLOSED
                    serial.add_data(d1,d2,d3,claw)
                    print_data = serial.transmit()
#                    print(print_data)
# Loop ends
    quit = cam.quit_check()
    if quit == True:
#        print("QUITTING")
        break
# Close Camera
cam.close()