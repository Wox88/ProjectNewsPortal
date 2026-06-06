import logging
from django.conf import settings
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from news.models import User, Post, Category
from django.urls import reverse
from django.contrib.sites.models import Site

logger = logging.getLogger(__name__)

def send_weekly_digest():
    now = timezone.now()
    week_ago = now - timedelta(days=7)

    current_site = Site.objects.get_current()
    domain = current_site.domain

    categories_with_subscribers = Category.objects.filter(
        subscribers__isnull=False
    ).distinct().prefetch_related('subscribers')

    for category in categories_with_subscribers:
        subscribers = category.subscribers.all()


        new_posts = Post.objects.filter(
            category=category,
            time_in__gte=week_ago
        ).prefetch_related('category')

        if not new_posts.exists():
            continue

        for user in subscribers:
            if not user.email:
                continue

            posts_list = []
            for post in new_posts:
                post_url = f"https://127.0.0.1:8000/news/{domain}{reverse('post_detail', kwargs={'pk': post.pk})}"
                posts_list.append({
                    'title': post.name_of_post,
                    'preview': post.preview(),
                    'url': post_url
                })

            message = f"Здравствуйте, {user.username}!\n\n"
            message += f"В категории '{category.name}' появились новые публикации за последнюю неделю:\n\n"

            for post_info in posts_list:
                message += f"• {post_info['title']}\n"
                message += f"  {post_info['preview']}\n"
                message += f"  Читать: {post_info['url']}\n\n"

            message += "\nС уважением,\nВаша новостная платформа"

            try:
                send_mail(
                    subject=f'Еженедельный дайджест: новые статьи в категории "{category.name}"',
                    message=message,
                    from_email='AlexNoskov027@yandex.ru',
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                logger.info(f"Рассылка отправлена пользователю {user.email} по категории {category.name}")
            except Exception as e:
                logger.error(f"Ошибка отправки рассылки пользователю {user.email}: {e}")

def delete_old_job_executions(max_age=604_800):
    DjangoJobExecution.objects.delete_old_job_executions(max_age)

class Command(BaseCommand):
    help = "Runs apscheduler for weekly digest emails."

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")

        scheduler.add_job(
            send_weekly_digest,
            trigger=CronTrigger(day_of_week='sun', hour=9, minute=0),
            id='weekly_digest',
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Added job 'weekly_digest' for weekly email notifications.")

        scheduler.add_job(
            delete_old_job_executions,
            trigger=CronTrigger(day_of_week='mon', hour=0, minute=0),
            id='delete_old_job_executions',
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Added weekly job: 'delete_old_job_executions'.")

        try:
            logger.info("Starting scheduler...")
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Stopping scheduler...")
            scheduler.shutdown()
            logger.info("Scheduler shut down successfully!")