import os
import cv2
import time
import pymysql
import numpy as np
from pathlib import Path
from datetime import datetime
import threading
from Secure.StreamManager.AI.human_detection import HumanDetector

from Secure.StreamManager.EKFfilter import EKF

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# media directory 생성
MEDIA_ROOT = BASE_DIR / 'static/media'
if not os.path.exists(MEDIA_ROOT):
    os.makedirs(MEDIA_ROOT)

def connect_to_db():
    _DB = pymysql.connect(host='localhost', user='secure', password='1234', db='secure')
    return _DB

def save_event(where: str, what: str):
    activate = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    name = "event " + activate + '.jpg'
    DB = connect_to_db()
    cursor = DB.cursor()
    print(name)

    event = f"""
    insert into event(`where`, event, path) values ( '{where}' , '{what}' , '{name}' );
    """

    cursor.execute(event)
    DB.commit()
    cursor.close()


def save_light(where: str):
    what = "점등감지"
    DB = connect_to_db()
    cursor = DB.cursor()
    event = f"""
    insert into event(`where`, event) values ( '{where}' , '{what}');
    """
    cursor.execute(event)
    DB.commit()
    cursor.close()

def save_with_img(what,where,path_name):
    DB = connect_to_db()
    cursor = DB.cursor()
    event = f"""
        insert into event(`where`, event, path) values ( '{where}' , '{what}', '{path_name}');
        """
    cursor.execute(event)
    DB.commit()
    cursor.close()

class StreamManager(object):
    # camera source <default = inter camera>
    src = 0
    name = "0번"
    _detectable_ = True

    replacement_img = "static/images/no_data.png"  # NO DATA IMG
    light_off_on = ["static/images/light-off.png", "static/images/light-on.png"]

    # 민감도
    sensitivity = 20  # 얼마나 급격한 변화를 감지할 것인가 ?
    Q = np.array([[.5]])  # 실제값 변화에 민감해짐! (노이즈 공분산) 소수점 변화에도 민감하게 반응합니다!!!
    R = np.array([[10]])  # 필터 예측 모델을 더 신뢰함. (측정 노이즈 공분산)
    ekf = EKF(Q, R)

    timestamps = []
    filtered_brightness_means = []

    is_turned_on = True  # 불이 켜져 있는가?
    overlay = cv2.imread(light_off_on[0] if not is_turned_on else light_off_on[1], cv2.IMREAD_UNCHANGED)

    # 사람인식
    human_detector = HumanDetector()

    # FIXME: 카메라 정보를 얻어오지 못할 시 발생하는 에러 핸들 추가.
    def __init__(self, server=src, name=name, detectable=_detectable_):  # 초기 카메라 구성등...
        self.detect_human_clock = 0

        self.cam = cv2.VideoCapture(server)
        if not self.cam.isOpened():
            pass
        ret, self.frame = self.cam.read()

        threading.Thread(target=self.update, args=()).start()  # 카메라 갱신을 위한 스레드

    def __del__(self):  # 카메라 해제
        self.cam.release()

    # ** Thread Function **
    # 카메라 업데이트 함수로,
    # 스레드 함수임.
    def update(self):
        while True:
            ret, self.frame = self.cam.read()
            if not ret and not self._detectable_:
                continue
            else:
                self.detect_brightness_change()  # 소등점등 감지
                if int(time.time() - self.detect_human_clock) >= 5:  # 한 번 감지하면 5초동안 감지 안함.
                    person_count = self.human_detector.detect_persons_no_frame(self.frame)  # 사람감지
                    if person_count > 0:  # 사람이 감지된 경우
                        self.detected_human(person_count)  # 사람감지 메서드
                self.overlay = cv2.imread(self.light_off_on[0] if not self.is_turned_on else self.light_off_on[1], cv2.IMREAD_UNCHANGED)
                self.add_overlay()

    def get_frame(self):
        return self.frame

    def get_frame_jpg(self):
        image = self.frame
        _, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()

    def gen(self):
        while True:
            frame = self.get_frame_jpg()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

    # 실시간 밝기 변화 감지 소등 및 점등감지
    def detect_brightness_change(self):
        # HSV변환 및 V 채널
        value = cv2.cvtColor(self.frame, cv2.COLOR_BGR2HSV)[:, :, 2]
        mean_brightness = np.mean(value)
        # EKF 업데이트
        self.ekf.predict()
        self.ekf.update(mean_brightness)
        filtered_brightness = self.ekf.x[0, 0]

        # 소등 및 점등 감지
        if len(self.filtered_brightness_means) > 0:
            brightness_change = filtered_brightness - self.filtered_brightness_means[-1]

            if self.is_turned_on and (brightness_change < - self.sensitivity or mean_brightness <= 12):
                self.is_turned_on = False
                save_light(f"{self.name} 카메라")
                print(f'\033[93m 소등 감지 \033[0m')

            if not self.is_turned_on and (brightness_change > self.sensitivity):
                self.is_turned_on = True
                print(f'\033[96m 점등 감지 \033[0m')

        self.filtered_brightness_means.append(filtered_brightness)

    # 사람 감지 시 발생될 이벤트
    def detected_human(self, person_count):
        print(f"{self.name}cam timer : {int(time.time() - self.detect_human_clock)} detected : {person_count}")
        self.detect_human_clock = time.time()
        file_name = f"{datetime.now()}-{self.name}cam.jpg"
        media_path = os.path.join(MEDIA_ROOT, file_name)
        cv2.imwrite(media_path, self.frame)
        save_with_img(f"사람감지 {person_count}명",self.name,"/"+file_name)

    # 사람인지 찾아줘
    def detect_human(self):
        detector = HumanDetector()
        pass

    # 오버레이 추가
    def add_overlay(self):
        if self.overlay is not None:
            overlay_h, overlay_w = self.overlay.shape[:2]
            frame_h, frame_w = self.frame.shape[:2]

            # 오버레이 이미지 크기 줄이기
            new_overlay_w = overlay_w // 8
            new_overlay_h = overlay_h // 8
            resized_overlay = cv2.resize(self.overlay, (new_overlay_w, new_overlay_h))

            # 우측 상단 오버레이
            x_offset = frame_w - new_overlay_w - 10
            y_offset = 0 + 10

            if resized_overlay.shape[2] == 4:
                alpha_mask = resized_overlay[:, :, 3] / 255.0
                alpha_inv = 1.0 - alpha_mask

                for c in range(0, 3):
                    self.frame[y_offset:y_offset + new_overlay_h, x_offset:x_offset + new_overlay_w, c] = (
                            alpha_mask * resized_overlay[:, :, c] +
                            alpha_inv * self.frame[y_offset:y_offset + new_overlay_h, x_offset:x_offset + new_overlay_w,
                                        c]
                    )
            else:
                self.frame[y_offset:y_offset + new_overlay_h, x_offset:x_offset + new_overlay_w] = resized_overlay

    # 이벤트 발생시 이미지 저장.
    def save_capture(self):
        pass

# This code is for test the camera.
if __name__ == '__main__':
    try:
        stream_manager = StreamManager()
        cv2.imshow("stream_manager", stream_manager.get_frame())
    except Exception as e:
        print(e)
