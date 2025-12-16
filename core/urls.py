from django.urls import path
from .views import download_game

urlpatterns = [
    path("download/<slug:slug>/", download_game, name="download_game"),
]
