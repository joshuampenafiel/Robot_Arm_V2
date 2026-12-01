import numpy as np
import config
bicep = config.BICEP_LENGTH
forearm = config.FOREARM_LENGTH
human_reach = config.HUMAN_REACH
max_angle = config.MAX_ANGLE
min_angle = config.MIN_ANGLE
class KINEMATICS:
    def scale(self, target):
        scale_factor = 0.95 * (bicep + forearm) / config.HUMAN_REACH
        return tuple(v * scale_factor for v in target)

    def IK_check(self,target):
        print("    target is ", target)
        if target == None:
            return False
        self.target_x,self.target_y,self.target_z = target
        self.r = np.hypot(self.target_x,self.target_z)
        self.d = np.hypot(self.r,self.target_y)
        print("    r is ", self.r)
        print("    d is ", self.d)
        if self.d > bicep + forearm:
            print("too far away ")
            return False
        if self.d < abs(bicep - forearm):
            print("too close")
            return False
        return True          
    def IK(self):
        #because media pipe considers y as up and down that is the axis here
        q1 = np.arctan2(self.target_z,self.target_x)
        cos_D = (forearm**2-self.d**2+bicep**2)/(2*forearm*bicep)
        q3 = np.pi - np.arccos(np.clip(cos_D, -1, 1))

        # Shoulder: angle between link1 and target direction
        phi = np.arctan2(self.target_y, self.r)
        cos_beta = (bicep**2 + self.d**2 - forearm**2) / (2 * bicep * self.d)
        beta = np.arccos(np.clip(cos_beta, -1, 1))
        q2 = phi - beta  # elbow-up
        r_fk = bicep*np.cos(q2) + forearm*np.cos(q2 + q3)   
        self.y_fk = bicep*np.sin(q2) + forearm*np.sin(q2 + q3)
        self.x_fk = r_fk*np.cos(q1)
        self.z_fk = r_fk*np.sin(q1)
        print("    x:", self.x_fk, "    y:", self.y_fk, "    z:", self.z_fk)
        return q1, q2, q3
    
    def to_servo(self, deg, offset, direction):
        deg = offset + direction + np.degrees(deg)
        return max(min_angle, min(max_angle, deg))

    def check(self):
        if (self.target_x - config.POS_TOLERANCE <= self.x_fk and 
            self.x_fk <= self.target_x + config.POS_TOLERANCE and
            self.target_y - config.POS_TOLERANCE <= self.y_fk and
            self.y_fk <= self.target_y + config.POS_TOLERANCE and
            self.target_z - config.POS_TOLERANCE <= self.z_fk and
            self.z_fk <= self.target_z + config.POS_TOLERANCE):
            print("     The check is True")
            return True
        return False