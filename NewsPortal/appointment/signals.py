from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import mail_managers
from appointment.models import Appointment


@receiver(post_save, sender=Appointment)
def notify_managers_appointment(sender, instance, created, **kwargs):
    if created:
        subject = 'Новый пост'
        text = (f'Добавлен новый пост: {instance.name_of_post}')

        mail_managers(
            subject=subject,
            message=text,
            fail_silently=False,
        )