import cv2
import pyautogui
import numpy as np
import time

print("="*70)
print("3-COLOR MOUSE CONTROLLER")
print("RED = MOVE | BLUE = RIGHT CLICK | GREEN = LEFT CLICK")
print("="*70)


screen_w, screen_h = pyautogui.size()
print(f"Screen: {screen_w}x{screen_h}")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print(" Camera 0 failed, trying camera 1...")
    cap = cv2.VideoCapture(1)

if not cap.isOpened():
    print("Camera not found")
    exit()

print("Camera connected")


RED_LOWER1 = np.array([0, 150, 100])    
RED_UPPER1 = np.array([10, 255, 255])
RED_LOWER2 = np.array([170, 150, 100])
RED_UPPER2 = np.array([180, 255, 255])

BLUE_LOWER = np.array([90, 150, 50])   
BLUE_UPPER = np.array([130, 255, 255])

GREEN_LOWER = np.array([40, 100, 50])   
GREEN_UPPER = np.array([90, 255, 255])

fps_counter = 0
fps_time = time.time()
last_click_time = 0
CLICK_DELAY = 0.5 

print("\n" + "="*70)
print(" CONTROL MAPPING:")
print(" RED object in camera = MOUSE MOVEMENT")
print(" BLUE object show = RIGHT CLICK (instantly)")
print(" GREEN object show = LEFT CLICK (instantly)")
print(" No colors = Mouse stops")
print("  SPACEBAR = Pause/Resume")
print(" 'Q' key = Quit program")
print("="*70 + "\n")

smooth_x, smooth_y = screen_w//2, screen_h//2
SMOOTHING_FACTOR = 0.3  

paused = False

try:
    print(" Starting 3-Color Mouse Controller...")
    print(" TIP: Use bright colored objects in good lighting")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Camera frame error")
            break
        
       
        frame = cv2.flip(frame, 1)
    
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        height, width = frame.shape[:2]
        
     
        red_detected = False
        blue_detected = False
        green_detected = False
        target_x, target_y = screen_w//2, screen_h//2 
        
        
        red_mask1 = cv2.inRange(hsv, RED_LOWER1, RED_UPPER1)
        red_mask2 = cv2.inRange(hsv, RED_LOWER2, RED_UPPER2)
        red_mask = cv2.bitwise_or(red_mask1, red_mask2)
        
        kernel = np.ones((3, 3), np.uint8)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
        
        red_contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if red_contours:
            largest_red = max(red_contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_red)
            
            if area > 100:  
                red_detected = True
                M = cv2.moments(largest_red)
                if M['m00'] > 0:
                    red_x = int(M['m10'] / M['m00'])
                    red_y = int(M['m01'] / M['m00'])
                    
            
                    target_x = int(np.interp(red_x, [0, width], [0, screen_w]))
                    target_y = int(np.interp(red_y, [0, height], [0, screen_h]))
                    
                   
                    smooth_x = smooth_x * (1 - SMOOTHING_FACTOR) + target_x * SMOOTHING_FACTOR
                    smooth_y = smooth_y * (1 - SMOOTHING_FACTOR) + target_y * SMOOTHING_FACTOR
                    
                    
                    cv2.drawContours(frame, [largest_red], -1, (0, 0, 255), 2)
                    cv2.circle(frame, (red_x, red_y), 10, (0, 0, 255), -1)
                    cv2.putText(frame, "RED - MOVE", (red_x-40, red_y-25),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
       
        blue_mask = cv2.inRange(hsv, BLUE_LOWER, BLUE_UPPER)
        blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_OPEN, kernel)
        blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_CLOSE, kernel)
        
        blue_contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if blue_contours:
            largest_blue = max(blue_contours, key=cv2.contourArea)
            if cv2.contourArea(largest_blue) > 50:
                blue_detected = True
                M = cv2.moments(largest_blue)
                if M['m00'] > 0:
                    blue_x = int(M['m10'] / M['m00'])
                    blue_y = int(M['m01'] / M['m00'])
                    
                    
                    cv2.drawContours(frame, [largest_blue], -1, (255, 0, 0), 2)
                    cv2.circle(frame, (blue_x, blue_y), 8, (255, 0, 0), -1)
                    cv2.putText(frame, "BLUE - RIGHT CLICK", (blue_x-60, blue_y-25),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

        green_mask = cv2.inRange(hsv, GREEN_LOWER, GREEN_UPPER)
        green_mask = cv2.morphologyEx(green_mask, cv2.MORPH_OPEN, kernel)
        green_mask = cv2.morphologyEx(green_mask, cv2.MORPH_CLOSE, kernel)
        
        green_contours, _ = cv2.findContours(green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if green_contours:
            largest_green = max(green_contours, key=cv2.contourArea)
            if cv2.contourArea(largest_green) > 50:
                green_detected = True
                M = cv2.moments(largest_green)
                if M['m00'] > 0:
                    green_x = int(M['m10'] / M['m00'])
                    green_y = int(M['m01'] / M['m00'])
                    
                
                    cv2.drawContours(frame, [largest_green], -1, (0, 255, 0), 2)
                    cv2.circle(frame, (green_x, green_y), 8, (0, 255, 0), -1)
                    cv2.putText(frame, "GREEN - LEFT CLICK", (green_x-60, green_y-25),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        current_time = time.time()
        
        if not paused:
           
            if red_detected:
                pyautogui.moveTo(int(smooth_x), int(smooth_y), duration=0.05)
            
            
            if blue_detected and (current_time - last_click_time) > CLICK_DELAY:
                pyautogui.rightClick()
                last_click_time = current_time
                print(f"  RIGHT CLICK at ({int(smooth_x)}, {int(smooth_y)})")
                cv2.putText(frame, "RIGHT CLICK!", (width//2-100, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 0, 0), 3)
            

            elif green_detected and (current_time - last_click_time) > CLICK_DELAY:
                pyautogui.click()
                last_click_time = current_time
                print(f"🖱️  LEFT CLICK at ({int(smooth_x)}, {int(smooth_y)})")
                cv2.putText(frame, "LEFT CLICK!", (width//2-100, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        
        fps_counter += 1
        if current_time - fps_time >= 1.0:
            fps = fps_counter
            fps_counter = 0
            fps_time = current_time
        
        cv2.rectangle(frame, (5, 5), (400, 140), (0, 0, 0), -1)
        
        active_colors = ""
        if red_detected: active_colors += " "
        if blue_detected: active_colors += " "
        if green_detected: active_colors += " "
        
        cv2.putText(frame, f"ACTIVE: {active_colors if active_colors else 'None'}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.putText(frame, f"MOUSE: ({int(smooth_x)}, {int(smooth_y)})", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 255), 2)
        
        cv2.putText(frame, f"STATUS: {'PAUSED' if paused else 'RUNNING'}", 
                   (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 
                   (255, 100, 100) if paused else (100, 255, 100), 2)
        
        cv2.putText(frame, "Red=Move | Blue=Right | Green=Left | SPACE=Pause | Q=Quit", 
                   (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
    
        window_title = "3-COLOR MOUSE: Red=Move | Blue=Right | Green=Left | Q=Quit"
        if paused:
            window_title += " | PAUSED"
        
        cv2.imshow(window_title, frame)

        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            print("\n Program stopped by user")
            break
        elif key == ord(' '):  
            paused = not paused
            status = "PAUSED" if paused else "RESUMED"
            print(f"  {status}")
            time.sleep(0.3)

        if smooth_x < 10 and smooth_y < 10:
            print("  Emergency stop: Mouse in corner")
            break

except KeyboardInterrupt:
    print("\n Program interrupted")

except Exception as e:
    print(f" Error: {e}")

finally:
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n" + "="*70)
    print(" PROGRAM COMPLETED SUCCESSFULLY")
    print("="*70)
    print(" SUMMARY:")
    print("- Red object = Smooth mouse movement")
    print("- Blue object = Instant right click")
    print("- Green object = Instant left click")
    print("- SPACEBAR = Pause/Resume")
    print("- 'Q' = Quit program")
    print("="*70)