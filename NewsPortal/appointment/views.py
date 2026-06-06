from django.contrib.auth.models import User
from django.core.mail import EmailMultiAlternatives
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.generic import TemplateView
from news.models import Post
from news.models import Category
from appointment.models import Appointment



class AppointmentView(TemplateView):
    template_name = 'appointment_created.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.post = self.request.GET.get('post')
        user_id = self.request.GET.get('user_id')
        category_id = self.request.GET.get('category_id')

        if user_id:
            user = get_object_or_404(User, id=int(user_id))
            context['user'] = user

        if category_id:
            category = get_object_or_404(Category, id=int(category_id))
            context['category'] = category

        return context

    def post(self, request, *args, **kwargs):
        user_id = request.POST.get('user_id')
        category_id = request.POST.get('category_id')
        post_name = request.POST.get('name_of_post')
        post_text = request.POST.get('text_of_post')
        user = get_object_or_404(User, id=int(user_id))
        category = get_object_or_404(Category, id=int(category_id))
        post = Post.objects.filter(name=post_name).first()

        appointment = Appointment.objects.create(
            name_of_user=user,
            category_of_post=category,
            text_of_message=f'Здравствуйте {user.username}, '
                            f'в категории {category.name}, '
                            f'новая запись {post.name}: {post_text[0:49]}'
        )
        appointment.save()

        html_content = render_to_string(
            self.template_name,
            {'appointment': appointment}
        )

        msg = EmailMultiAlternatives(
            subject=f'Новая запись: {post.name}',
            body=appointment.text_of_message,
            from_email='AlexNoskov027@yandex.ru',
            to=[user.email],
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()

        return render(request, self.template_name, {'appointment': appointment})