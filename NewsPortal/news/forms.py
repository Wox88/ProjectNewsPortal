from allauth.account.forms import SignupForm
from django import forms
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone
from .models import Post, Author
from datetime import datetime, date, time


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = [
            'author',
            'category',
            'name_of_post',
            'text_of_post',
            'rating'
        ]

    def clean(self):
        cleaned_data = super().clean()
        author = self.cleaned_data.get('author')
        if author is None:
            raise ValidationError("Не указан автор.")

        try:
            user = author.user
            current_author = Author.objects.get(user=user)
        except Author.DoesNotExist:
            raise ValidationError("У вас нет профиля автора. Обратитесь к администратору.")

        today = date.today()
        start_of_day = timezone.make_aware(
            datetime.combine(today, time.min)
        )

        today_posts_count = Post.objects.filter(
            author=current_author,
            time_in__gte=start_of_day
        ).count()

        if today_posts_count >= 3:
            html_content = render_to_string(
                'daily_limit_exceeded.html',
                {'user': user, 'post_count': today_posts_count}
            )
            msg = EmailMultiAlternatives(
                subject='Превышен лимит публикаций',
                body=(
                    f'Здравствуйте, {user.username}!\n\n'
                    'Вы не можете публиковать более 3 постов в сутки.\n'
                    f'Сегодня вы уже опубликовали {today_posts_count} новостей.'
                ),
                from_email='AlexNoskov027@yandex.ru',
                to=[user.email],
            )
            msg.attach_alternative(html_content, "text/html")
            try:
                msg.send()
            except Exception as e:
                print(f"Ошибка отправки email: {e}")

            raise ValidationError(
                "Вы не можете публиковать более 3 новостей в сутки. "
                f"Сегодня вы уже опубликовали {today_posts_count} постов."
            )

        return cleaned_data

class SubscribeForm(forms.Form):
    category_id = forms.IntegerField(widget=forms.HiddenInput())

class BasicSignupForm(SignupForm):
    def save(self, request):
        user = super(BasicSignupForm, self).save(request)
        basic_group = Group.objects.get(name='common')
        basic_group.user_set.add(user)
        return user