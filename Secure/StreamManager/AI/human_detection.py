import torch
import cv2
import numpy as np
from pathlib import Path
import sys

yolov5_path = str(Path(__file__).resolve().parent)
sys.path.append(yolov5_path)

from models.common import DetectMultiBackend
from utils.general import non_max_suppression, scale_boxes
from utils.torch_utils import select_device

class HumanDetector:
    def __init__(self):
        model_path = str(Path(__file__).resolve().parent / 'yolov5s.pt')  # YOLOv5s
        self.model = DetectMultiBackend(model_path, dnn=False, data='coco128.yaml')
        self.PERSON_CLASS_ID = 0
        self.img_size = (640, 640)  # YOLOv5s 모델 640x640 input

    def detect_persons(self, frame, conf_threshold=0.70):
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_rgb = cv2.resize(img_rgb, self.img_size)
        img_rgb = img_rgb.transpose(2, 0, 1)
        img_rgb = np.ascontiguousarray(img_rgb)
        img_tensor = torch.from_numpy(img_rgb).to(select_device("cpu"))
        img_tensor = img_tensor.float() / 255
        if img_tensor.ndimension() == 3:
            img_tensor = img_tensor.unsqueeze(0)

        pred = self.model(img_tensor)
        pred = non_max_suppression(pred, 0.25, 0.45, classes=[self.PERSON_CLASS_ID], agnostic=False)

        person_count = 0
        for i, det in enumerate(pred):
            if len(det):
                det[:, :4] = scale_boxes(img_tensor.shape[2:], det[:, :4], frame.shape).round()

                for *xyxy, conf, cls in reversed(det):
                    if conf >= conf_threshold:
                        label = "Human"# {conf:.2f}"
                        cv2.rectangle(frame, (int(xyxy[0]), int(xyxy[1])), (int(xyxy[2]), int(xyxy[3])), (0, 255, 255), 2)
                        cv2.putText(frame, label, (int(xyxy[0]), int(xyxy[1]) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                                    (255, 0, 0), 2)
                        person_count += 1
        return frame, person_count
    def detect_persons_no_frame(self, frame, conf_threshold=0.70):
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_rgb = cv2.resize(img_rgb, self.img_size)
        img_rgb = img_rgb.transpose(2, 0, 1)
        img_rgb = np.ascontiguousarray(img_rgb)
        img_tensor = torch.from_numpy(img_rgb).to(select_device("cpu"))
        img_tensor = img_tensor.float() / 255
        if img_tensor.ndimension() == 3:
            img_tensor = img_tensor.unsqueeze(0)

        pred = self.model(img_tensor)
        pred = non_max_suppression(pred, 0.25, 0.45, classes=[self.PERSON_CLASS_ID], agnostic=False)

        person_count = 0
        for i, det in enumerate(pred):
            if len(det):
                det[:, :4] = scale_boxes(img_tensor.shape[2:], det[:, :4], frame.shape).round()

                for *xyxy, conf, cls in reversed(det):
                    if conf >= conf_threshold:
                        person_count += 1
        return person_count
class Webcam:
    def __init__(self, camera=0):
        self.cap = cv2.VideoCapture(camera)
        if not self.cap.isOpened():
            raise Exception("Error: Camera Open ERROR")

    def __del__(self):
        self.cap.release()

    def get_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            raise Exception("Error: Could not read Camera.")
        return frame

    def show_frame(self, frame):
        cv2.imshow('Test camera', frame)

    def wait_key(self, delay=1):
        return cv2.waitKey(delay)

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()


def test_human_detection(cam=0):
    detector = HumanDetector()
    webcam = Webcam(cam)

    while True:
        try:
            frame = webcam.get_frame()  # 프레임 읽고
            frame, _ = detector.detect_persons(frame)  # 인지해주고
            person_count = detector.detect_persons_no_frame(frame)
            webcam.show_frame(frame)  # 프레임 보여주기
            print(f"Number of persons: {person_count}")

            if webcam.wait_key(1) & 0xFF == ord('q'):
                break
        except Exception as e:
            print(str(e))
            break

    # 종료 시
    webcam.release()

if __name__ == "__main__":
    test_human_detection(0)