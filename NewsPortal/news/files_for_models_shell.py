from django.contrib.auth.models import User
from .models import Author, Category, Post, Comment


user1 = User.objects.create_user('user1', password='password1')
user2 = User.objects.create_user('user2', password='password2')

author1 = Author.objects.create(user=user1)
author2 = Author.objects.create(user=user2)

categories = ['Технологии', 'Наука', 'Спорт', 'Искусство']
category_objects = [Category.objects.create(name=name) for name in categories]

post1 = Post.objects.create(author=author1, type='news', name_of_post='ИИ в 2024', text_of_post='')

post2 = Post.objects.create(author=author2, type='news', name_of_post='Кванты', text_of_post='')

post3 = Post.objects.create(author=author1, type='NE', name_of_post='Экзопланета', text_of_post='')

comment1 = Comment.objects.create(post=post1, user=user2, text_of_comment='Отлично!')
comment2 = Comment.objects.create(post=post1, user=user1, text_of_comment='Спасибо!')
comment3 = Comment.objects.create(post=post2, user=user2, text_of_comment='Интересно!')
comment4 = Comment.objects.create(post=post2, user=user1, text_of_comment='Вау!')

post1.like()
post2.like()
post2.dislike()

author1.update_rating()
author2.update_rating()

best_author = Author.objects.order_by('-rating').first()
print(f"Лучший: {best_author.user.username} (рейтинг: {best_author.rating})")

best_news = Post.objects.filter(type='AR').order_by('-rating').first()
print(f"\nЛучшая статья: {best_news.name_of_post}, автор: {best_news.author.user.username}")

comments = Comment.objects.filter(post=best_news)
for c in comments:
    print(f"{c.user.username}: {c.text_of_comment}")