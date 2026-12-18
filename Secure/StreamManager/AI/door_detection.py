import torch
import cv2
import numpy as np
from pathlib import Path
import sys

# Add YOLOv5 directory to the Python path
yolov5_path = str(Path(__file__).resolve().parent)
sys.path.append(yolov5_path)

from models.common import DetectMultiBackend
from utils.general import non_max_suppression, scale_boxes
from utils.torch_utils import select_device

# Model and data paths
model_path = str(Path(__file__).resolve().parent / 'door.pt')
data_path = str(Path(__file__).resolve().parent / 'door_data.yaml')

# Load the model
device = select_device('')
model = DetectMultiBackend(model_path, device=device, dnn=False, data=data_path)

# Open the webcam
cap = cv2.VideoCapture(0)


def is_door_open(bbox, image):
    x1, y1, x2, y2 = map(int, bbox)
    door_region = image[y1:y2, x1:x2]
    gray_door = cv2.cvtColor(door_region, cv2.COLOR_BGR2GRAY)
    mean_intensity = np.mean(gray_door)
    return mean_intensity > 127


while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Resize the frame to 640x640
    resized_frame = cv2.resize(frame, (640, 640))
    # BGR image to RGB
    img_rgb = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)

    # Convert the image to a tensor and add batch dimension
    img_tensor = torch.from_numpy(img_rgb).permute(2, 0, 1).float().unsqueeze(0) / 255.0

    # Run the model
    pred = model(img_tensor)

    # Apply non-max suppression
    pred = non_max_suppression(pred, conf_thres=0.25, iou_thres=0.45, classes=None, agnostic=False)[0]

    # Process the detections
    if pred is not None and len(pred):
        pred[:, :4] = scale_boxes(img_tensor.shape[2:], pred[:, :4], frame.shape).round()

        for det in pred:
            x1, y1, x2, y2, conf, cls = det
            label = model.names[int(cls)]

            if label == 'door':
                color = (0, 255, 0)
                if is_door_open((x1, y1, x2, y2), frame):
                    label += ' (open)'
                    color = (0, 0, 255)
                else:
                    label += ' (closed)'

                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                cv2.putText(frame, f'{label} {conf:.2f}', (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color,
                            2)

    # Display the result frame
    cv2.imshow('Detection', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
