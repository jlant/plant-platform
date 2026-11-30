from django.urls import path

from . import views

app_name = "downtime"
urlpatterns = [
    path("", views.reason_code_list, name="reason-code-list"),
]
