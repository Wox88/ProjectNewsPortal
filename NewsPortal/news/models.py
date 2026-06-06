from django.db import models
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms


class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.user}: {self.rating}'

    def update_rating(self):
        posts = Post.objects.filter(author=self)
        post_rating = sum(post.rating for post in posts) * 3
        author_comments = Comment.objects.filter(user=self.user)
        comment_rating = sum(comment.rating for comment in author_comments)
        comments_to_posts = Comment.objects.filter(post__author=self)
        comments_to_posts_rating = sum(comment.rating for comment in comments_to_posts)
        self.rating = post_rating + comment_rating + comments_to_posts_rating
        self.save()

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    subscribers = models.ManyToManyField(User, related_name='subscribed_categories')

    def __str__(self):
        return f'{self.name}'

class Post(models.Model):
    news = 'NE'
    article = 'AR'
    POSITIONS = [
        (news, 'Новость'),
        (article, 'Статья'),
    ]
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    type = models.CharField(max_length=2, choices=POSITIONS)
    time_in = models.DateTimeField(auto_now_add=True)
    category = models.ManyToManyField(Category, through='PostCategory')
    name_of_post = models.CharField(max_length=100)
    text_of_post = models.TextField()
    rating = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f'{self.name_of_post}: {self.text_of_post}'

    def like(self):
        self.rating += 1
        self.save()
        self.author.update_rating()

    def dislike(self):
        self.rating -= 1
        self.save()
        self.author.update_rating()

    def preview(self):
        return self.text_of_post[0:123] + '...'


class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.post.name_of_post}: {self.category.name}'


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text_of_comment = models.CharField(max_length=500)
    date_and_time = models.DateTimeField(auto_now_add=True)
    rating = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.user.username}: {self.text_of_comment}'

    def like(self):
        self.rating += 1
        self.save()
        if self.post.author:
            self.post.author.update_rating()

    def dislike(self):
        self.rating -= 1
        self.save()
        if self.post.author:
            self.post.author.update_rating()

class BaseRegisterForm(UserCreationForm):
    email = forms.EmailField(label = "Email")
    first_name = forms.CharField(label = "Имя")
    last_name = forms.CharField(label = "Фамилия")

    class Meta:
        model = User
        fields = ("username",
                  "first_name",
                  "last_name",
                  "email",
                  "password1",)