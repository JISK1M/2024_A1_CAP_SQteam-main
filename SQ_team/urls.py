"""
URL configuration for SQ_team project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path

from Secure import views

urlpatterns = [
    path('', views.main, name='main'),
    path('stream', views.stream1, name='stream'),
    path('stream2', views.stream2, name='stream2'),
    path('stream3', views.stream3, name='stream3'),
    path('about', views.about, name='about'),
    path('params', views.params, name='params'),
    path('event', views.event, name='event'),
    path('notices', views.notices, name='notices'),
    path('show_all',views.show_all, name='show_all'),
    path('notices/delete/<str:notice_title>/', views.delete_notice, name='delete_notice'),
    path('event/detail/<str:event>/', views.show_event,name='show_event')
]
