
# chat/urls.py
from django.urls import path
from .views import index, send_message
urlpatterns = [
    path("", index, name="index"),
    path("send_message", send_message, name="send_message"),
]