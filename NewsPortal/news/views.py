from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.sites.models import Site
from django.urls import reverse_lazy, reverse
from datetime import datetime
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .filters import PostFilter
from .forms import PostForm
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from .models import BaseRegisterForm
from django.views import View
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.core.mail import EmailMultiAlternatives
from django.views.generic import TemplateView
from django.template.loader import render_to_string
from .models import User, Post, Category, Author
from appointment.models import Appointment
from django.core.cache import cache
from .tasks import notification


class PostList(ListView):
    model = Post
    ordering = 'name_of_post'
    template_name = 'NewsPortal.html'
    context_object_name = 'news'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['time_now'] = datetime.utcnow()
        return context

class PostSearch(ListView):
    model = Post
    template_name = 'news_search.html'
    context_object_name = 'search/'

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['time_now'] = datetime.utcnow()
        context['filterset'] = self.filterset
        return context

class PostDetail(DetailView):
    model = Post
    template_name = 'NewsPostID.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['time_now'] = datetime.utcnow()
        context['next_sale'] = None
        return context

class PostCreate(PermissionRequiredMixin, CreateView):
    form_class = PostForm
    model = Post
    template_name = 'NewsCreate.html'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')

    def form_valid(self, form):
        post = form.save(commit=False)
        post.type = 'NE'
        post.save()

        notification().delay(post.id)

        current_site = Site.objects.get_current()
        domain = current_site.domain

        categories_with_subscribers = Category.objects.filter(subscribers__isnull=False).distinct()

        for category in categories_with_subscribers:
            subscribers = category.subscribers.all()
            for u in subscribers:
                appointment = Appointment.objects.create(
                    user=u,
                    category=category,
                    name_of_post=post.name_of_post,
                    text_of_post=post.text_of_post,
                )

                post_url = f"https://{domain}{reverse('post_detail', kwargs={'pk': post.pk})}"

                html_content = render_to_string('appointment_created.html', {'appointment': appointment})

                msg = EmailMultiAlternatives(
                    subject=f'Новая запись: {post.name_of_post}',
                    body=f'Здравствуйте {u.username}. '
                         f'В категории {category.name} '
                         f'опубликована свежая новость: {post.name_of_post}: {post.text_of_post}.'
                         f'Читать полную статью: {post_url}',
                    from_email='AlexNoskov027@yandex.ru',
                    to=[u.email],
                )
                msg.attach_alternative(html_content, "text/html")
                msg.send()

        return super().form_valid(form)


class PostUpdate(PermissionRequiredMixin, LoginRequiredMixin, UpdateView):
    form_class = PostForm
    model = Post
    template_name = 'news_edit.html'
    login_url = 'login/'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')

    def get_queryset(self):
        post_id = self.kwargs.get('pk')
        cache_key = f"article_{post_id}"
        cached_post = cache.get(cache_key)

        if cached_post is not None:
            return Post.objects.filter(id=cached_post.id)

        post = get_object_or_404(Post, id=post_id)
        cache.set(cache_key, post, 300)
        return Post.objects.filter(id=post.id)

    def form_valid(self, form):
        post = form.save(commit=False)
        if not post.author:
            try:
                post.author = Author.objects.get(user=self.request.user)
            except Author.DoesNotExist:
                form.add_error(None, "У вас нет профиля автора. Обратитесь к администратору.")
                return self.form_invalid(form)

        post.save()
        cache_key = f"article_{post.id}"
        cache.set(cache_key, post, 300)

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('post_list')

class PostDelete(PermissionRequiredMixin, DeleteView):
    model = Post
    template_name = 'news_delete.html'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')


class ArticleCreate(PermissionRequiredMixin, CreateView):
    form_class = PostForm
    model = Post
    template_name = 'ArticleCreate.html'
    context_object_name = 'news/article/create/'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')

    def form_valid(self, form):
        post = form.save(commit=False)
        post.type = 'AR'
        post.save()
        return super().form_valid(form)

class ArticleUpdate(PermissionRequiredMixin, LoginRequiredMixin, UpdateView):
    form_class = PostForm
    model = Post
    template_name = 'article_edit.html'
    login_url = 'login/'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')

    def get_queryset(self):
        try:
            author = Author.objects.get(user=self.request.user)
        except Author.DoesNotExist:
            return Post.objects.none()
        return Post.objects.filter(author=author)

    def form_valid(self, form):
        post = form.save(commit=False)
        if not post.author:
            try:
                post.author = Author.objects.get(user=self.request.user)
            except Author.DoesNotExist:
                form.add_error(None, "У вас нет профиля автора. Обратитесь к администратору.")
                return self.form_invalid(form)
        post.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('post_list')

class ArticleDelete(PermissionRequiredMixin, DeleteView):
    model = Post
    template_name = 'article_delete.html'
    success_url = reverse_lazy('post_list')
    permission_required = ('news.add_post', 'news.change_post')

class BaseRegisterView(CreateView):
    model = User
    form_class = BaseRegisterForm
    success_url = '/'

    def form_valid(self, form):
        user = super().form_valid(form).instance

        subject = f'Добро пожаловать на сайт!'

        body = (
            f'Здравствуйте, {user.username}!\n'
            f'Спасибо за регистрацию'
        )

        msg = EmailMultiAlternatives(
            subject=subject,
            body=body,
            from_email='AlexNoskov027@yandex.ru',
            to=[user.email],
        )
        msg.send()
        return super().form_valid(form)

class IndexView(LoginRequiredMixin, TemplateView):
    template_name = 'login.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_not_premium'] = not self.request.user.groups.filter(name='authors').exists()
        return context

@login_required
def upgrade_me(request):
    user = request.user
    authors_group = Group.objects.get(name='authors')
    if not request.user.groups.filter(name='authors').exists():
        authors_group.user_set.add(user)
    return redirect('/')

class MyView(PermissionRequiredMixin, View):
    permission_required = ('news.add_post',
                           'news.change_post')

class SubscribeListView(LoginRequiredMixin, TemplateView):
    template_name = 'subscribers.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        user = self.request.user
        subscribed_ids = Category.objects.filter(subscribers=user).values_list('id', flat=True)
        context['subscribed_ids'] = list(subscribed_ids)
        return context

    def post(self, request, *args, **kwargs):
        category_id = request.POST.get('category_id')
        if category_id:
            category = get_object_or_404(Category, id=category_id)
            user = request.user

            if user in category.subscribers.all():
                category.subscribers.remove(user)
            else:
                category.subscribers.add(user)

        return redirect('list_subscribers')

class UserSubscriptionsView(LoginRequiredMixin, ListView):
    template_name = 'subscribe.html'

    def get_queryset(self):
        return Category.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        subscribed_ids = Category.objects.filter(subscribers=user).values_list('id', flat=True)
        context['subscribed_ids'] = list(subscribed_ids)
        return context
