import cv2
import math

# State
image = None
image_copy = None
current_points = []   # for active calibration or measurement
measurements = []     # list of dicts: {p1, p2, distance_px, mm}
scale_mm_per_pixel = None  # dynamically set after calibration
calibrating = False   # flag if user is setting scale

# -------- Utilities --------
def draw_text_with_outline(img, text, org, font=cv2.FONT_HERSHEY_DUPLEX, scale=0.8,
                           text_color=(255, 255, 255), outline_color=(0, 0, 0),
                           thickness=1, line_type=cv2.LINE_AA):
    cv2.putText(img, text, org, font, scale, outline_color, thickness + 2, line_type)
    cv2.putText(img, text, org, font, scale, text_color, thickness, line_type)

def calculate_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def draw_all():
    global image_copy
    img = image.copy()

    # Draw saved measurements
    for idx, m in enumerate(measurements, start=1):
        p1, p2 = m['p1'], m['p2']
        mm, dist_px = m['mm'], m['distance_px']
        cv2.line(img, p1, p2, (0, 180, 0), 2)
        cv2.circle(img, p1, 6, (0, 0, 200), -1)
        cv2.circle(img, p2, 6, (0, 0, 200), -1)
        mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
        label = f"{idx}: {mm:.2f} mm ({dist_px:.1f}px)"
        draw_text_with_outline(img, label, (mid[0] + 10, mid[1] - 10))

    # Draw current points
    for i, pt in enumerate(current_points):
        cv2.circle(img, pt, 6, (255, 0, 255), -1)
        draw_text_with_outline(img, f"{i+1}", (pt[0] + 8, pt[1] - 8), scale=0.6)

    if len(current_points) == 2:
        p1, p2 = current_points
        cv2.line(img, p1, p2, (180, 180, 0), 1)
        dist_px = calculate_distance(p1, p2)

        if calibrating:
            draw_text_with_outline(img, f"Calibration: {dist_px:.1f}px",
                                   (p1[0] + 10, p1[1] - 10))
        elif scale_mm_per_pixel is not None:
            mm = dist_px * scale_mm_per_pixel
            mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            draw_text_with_outline(img, f"{mm:.2f} mm ({dist_px:.1f}px)",
                                   (mid[0] + 10, mid[1] - 10))

    image_copy = img
    cv2.imshow('Image', image_copy)

def mouse_callback(event, x, y, flags, param):
    global current_points, measurements, scale_mm_per_pixel, calibrating

    if event == cv2.EVENT_LBUTTONDOWN:
        current_points.append((x, y))
        if len(current_points) == 2:
            p1, p2 = current_points
            dist_px = calculate_distance(p1, p2)

            if calibrating:
                known_mm = float(input("Enter real-world length in mm: "))
                scale_mm_per_pixel = known_mm / dist_px
                print(f"Calibration complete: {scale_mm_per_pixel:.4f} mm/px")
                calibrating = False
            elif scale_mm_per_pixel is not None:
                mm = dist_px * scale_mm_per_pixel
                measurements.append({
                    'p1': p1, 'p2': p2,
                    'distance_px': dist_px, 'mm': mm
                })
                print(f"Measurement {len(measurements)}: {mm:.2f} mm ({dist_px:.1f}px)")
            else:
                print("Error: Please calibrate first (press 'k').")

            current_points = []
        draw_all()

# ---------- Main ----------
image = cv2.imread('estimation.jpeg')
if image is None:
    print("Error: Could not read the image.")
else:
    cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
    cv2.setMouseCallback('Image', mouse_callback)

    draw_all()

    print("Instructions:")
    print(" - Press 'k' to calibrate (click two points, enter real length in mm)")
    print(" - After calibration, click twice to measure")
    print(" - Press 'u' to undo last measurement, 'c' to clear all")
    print(" - Press 'q' to quit")

    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == ord('k'):
            calibrating = True
            current_points = []
            print("Calibration mode: click two points along known length.")
        elif key == ord('u') and measurements:
            measurements.pop()
            print("Undid last measurement.")
            draw_all()
        elif key == ord('c'):
            measurements.clear()
            current_points.clear()
            print("Cleared all measurements.")
            draw_all()
        elif key == ord('q'):
            break

    cv2.destroyAllWindows()
