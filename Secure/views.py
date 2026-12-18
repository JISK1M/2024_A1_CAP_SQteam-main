import base64
import urllib.parse
from datetime import datetime

import geocoder
import requests
from django.http import HttpResponse, StreamingHttpResponse, HttpResponseRedirect
from django.template import loader
from django.urls import reverse
from django.utils import timezone
from Secure.StreamManager import StreamManager
from django.shortcuts import get_object_or_404, redirect
from pathlib import Path

from Secure.models import *

# Stream page
def stream1(request):
    try:
        streaming = StreamManager.StreamManager(0, "1")
        return StreamingHttpResponse(streaming.gen(), content_type="multipart/x-mixed-replace;boundary=frame")
    except Exception as e:
        print("error : ", e)


def stream2(request):
    try:
        streaming = StreamManager.StreamManager("rtsp://210.99.70.120:1935/live/cctv001.stream", "2",detectable=False)
        return StreamingHttpResponse(streaming.gen(), content_type="multipart/x-mixed-replace;boundary=frame")
    except Exception as e:
        print("error : ", e)


def stream3(request):
    try:
        streaming = StreamManager.StreamManager("rtsp://210.99.70.120:1935/live/cctv015.stream", "3",detectable=False)
        return StreamingHttpResponse(streaming.gen(), content_type="multipart/x-mixed-replace;boundary=frame")
    except Exception as e:
        print("error : ", e)


def stream4(request):
    try:
        streaming = StreamManager.StreamManager("rtsp://210.99.70.120:1935/live/cctv049.stream", "4")
        return StreamingHttpResponse(streaming.gen(), content_type="multipart/x-mixed-replace;boundary=frame")
    except Exception as e:
        print("error : ", e)


# main / Index Page
# main page of this project.

BASE_DIR = Path(__file__).resolve().parent.parent

# media directory 생성
MEDIA_ROOT = BASE_DIR / 'media'
def show_event(request,img):
    template = loader.get_template('show_event.html')
    image = None
    # getimg
def main(request):
    template = loader.get_template('index.html')
    location = geocoder.ip('me').latlng
    endpoint = "https://api.open-meteo.com/v1/forecast"
    try:
        api_request = f"{endpoint}?latitude={location[0]}&longitude={location[1]}&hourly=temperature_2m"
        now = datetime.now()
        hour = now.hour
        meteo_data = requests.get(api_request).json()
        temp = meteo_data['hourly']['temperature_2m'][hour]
        temp = "temp : " + temp + "℃"
    except:
        temp = " "
    context = {'temp': temp}
    return HttpResponse(template.render(context, request))

# About Page
# show about us and our projects
def about(request):  # About Us
    template = loader.get_template('about.html')
    return HttpResponse(template.render({}, request))


def show_all(request):
    template = loader.get_template('cctv_all.htm')
    return HttpResponse(template.render({}, request))


# Notice board
def notices(request):
    # DB 업로드
    if request.method == 'POST':
        notice = notice_board(title=request.POST['title'], content=request.POST['content'], time=timezone.now())
        notice.save()
        return HttpResponseRedirect('notices')

    # Load DataBase
    notice_enable = notice_board.objects.all().order_by("-time")
    template = loader.get_template('notice_DB.html')
    context = {'title': '공지사항', 'notice_enable': notice_enable}
    return HttpResponse(template.render(context, request))


def delete_notice(request, notice_title):
    notice = get_object_or_404(notice_board, title=notice_title)
    notice.delete()
    return redirect(reverse('notices'))


# Show Event Page
def event(request):
    # Event 처리 로직
    event_enable = event_board.objects.all().order_by("-id")
    template = loader.get_template('event.html')
    context = {'event_enable': event_enable}
    return HttpResponse(template.render(context, request))

# 파라미터 수정 페이지 및 기능집합
TIME_OPTIONS = {
    0: "00", 1: "00:30", 2: "01", 3: "01:30", 4: "02", 5: "02:30", 6: "03", 7: "03:30",
    8: "04", 9: "04:30", 10: "05", 11: "05:30", 12: "06", 13: "06:30", 14: "07", 15: "07:30",
    16: "08", 17: "08:30", 18: "09", 19: "09:30", 20: "10", 21: "10:30", 22: "11", 23: "11:30",
    24: "12", 25: "12:30", 26: "13", 27: "13:30", 28: "14", 29: "14:30", 30: "15", 31: "15:30",
    32: "16", 33: "16:30", 34: "17", 35: "17:30", 36: "18", 37: "18:30", 38: "19", 39: "19:30",
    40: "20", 41: "20:30", 42: "21", 43: "21:30", 44: "22", 45: "22:30", 46: "23", 47: "23:30"
}
time_index = 43

detect_param = 80

def params(request):
    global time_index, detect_param  # 전역변수
    template = loader.get_template('params.html')

    if request.method == "POST":
        time_index = int(request.POST.get('time'))
        detect_param = request.POST.get('sensitivity')
        print(f"time idx : {time_index}\n detected_param : {detect_param}")

        return redirect('params')

    context = {
        'time_index': time_index if time_index is not None else '',
        'sensitivity': detect_param if detect_param is not None else '50',
        'time_options': TIME_OPTIONS
    }
    return HttpResponse(template.render(context, request))