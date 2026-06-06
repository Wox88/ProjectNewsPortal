from celery import shared_task
from datetime import timedelta, timezone

from .files_for_models_shell import categories
from .models import Post, User, Category
from django.core.mail import EmailMultiAlternatives


@shared_task
def message():
    week_ago = timezone.now() - timedelta(days=7)
    posts = Post.objects.filter(created_at__gte=week_ago)
    users = User.objects.filter(is_active=True, email__isnull=False).exclude(email='')

    for user in users:
        subject = f'Новости недели!'
        body = ('Новинки недели:\n' + '\n'.join([str(post) for post in posts]))

        msg = EmailMultiAlternatives(
            subject=subject,
            body=body,
            from_email='AlexNoskov027@yandex.ru',
            to=[user.email],
        )
        msg.send()

@shared_task
def notification(post_id):
    post = Post.objects.filter(id=post_id)
    categories = Post.category.all()

    for category in categories:
        subscribers = category.subscribers.filter(
            is_active=True,
            email__isnull=False
        ).exclude(email='')

        for user in subscribers:
            subject = f'В категории {category.name} новинка!'
            body = f'{post.name_of_post}: {post.text_of_post}'

            msg = EmailMultiAlternatives(
                subject=subject,
                body=body,
                from_email='AlexNoskov027@yandex.ru',
                to=[user.email],
            )
            msg.send()