import cv2
from pyzbar import pyzbar
import webbrowser
import pandas as pd
import os

def decode(frame):
    decoded_objects = pyzbar.decode(frame)
    for obj in decoded_objects:
        points = obj.polygon
        if len(points) > 4:
            hull = cv2.convexHull(
                np.array([point for point in points], dtype=np.float32)
            )
            hull = list(map(tuple, np.squeeze(hull)))
        else:
            hull = points
        n = len(hull)
        for j in range(0, n):
            cv2.line(frame, hull[j], hull[(j + 1) % n], (255, 0, 0), 2)
        label = f"{obj.type}: {obj.data.decode('utf-8')}"
        cv2.putText(frame, label, (obj.rect.left, obj.rect.top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    return decoded_objects

def log_codes(codes, history_log):
    for obj in codes:
        data = obj.data.decode("utf-8")
        entry = {
            'type': obj.type,
            'value': data
        }
        history_log.append(entry)

def scan_webcam(history_csv='scan_log.csv'):
    cap = cv2.VideoCapture(0)
    print("Press 'o' to open any scanned URL, 's' to save scanned codes to CSV, 'ESC' to quit.")
    url_to_open = None
    history_log = []

    while True:
        ret, frame = cap.read()
        if not ret: break
        codes = decode(frame)
        log_codes(codes, history_log)

        for obj in codes:
            data = obj.data.decode("utf-8")
            if obj.type == 'QRCODE' and data.startswith('http'):
                url_to_open = data
                cv2.putText(frame, "Press 'o' to open URL", (obj.rect.left, obj.rect.top + 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 255), 2)
        cv2.imshow("Barcode/QR Code Reader", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('o') and url_to_open:
            print(f"Opening {url_to_open}")
            webbrowser.open(url_to_open)
            url_to_open = None
        elif key == ord('s'):  # Save history log to CSV
            pd.DataFrame(history_log).drop_duplicates().to_csv(history_csv, index=False)
            print(f"Scan history saved to {history_csv}")

    cap.release()
    cv2.destroyAllWindows()

def scan_folder_images(folder_path, history_csv='folder_scan_log.csv'):
    history_log = []
    for file in os.listdir(folder_path):
        if not file.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue
        img_path = os.path.join(folder_path, file)
        frame = cv2.imread(img_path)
        codes = decode(frame)
        log_codes(codes, history_log)
        if len(codes) > 0:
            cv2.imshow(f"Scanned: {file}", frame)
            cv2.waitKey(500) # Show for half second
    pd.DataFrame(history_log).drop_duplicates().to_csv(history_csv, index=False)
    print(f"Batch image scan log saved to {history_csv}")
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Scan from webcam:
    scan_webcam(history_csv='scan_log.csv')
    # Batch scan folder (uncomment below to use):
    #scan_folder_images('images_folder', history_csv='folder_scan_log.csv')
