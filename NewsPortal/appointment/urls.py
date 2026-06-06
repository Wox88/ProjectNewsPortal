from django.urls import path
from appointment.views import AppointmentView

urlpatterns = [
    path('', AppointmentView.as_view(), name='appointment_created'),
]