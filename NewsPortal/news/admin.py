from django.contrib import admin
from .models import Author, Category, Post, PostCategory, Comment

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating')
    list_filter = ('rating',)
    search_fields = ('user__username',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('name_of_post', 'author', 'type', 'time_in', 'rating')
    list_filter = ('type', 'author', 'time_in', 'category')
    search_fields = ('name_of_post', 'text_of_post')

@admin.register(PostCategory)
class PostCategoryAdmin(admin.ModelAdmin):
    list_display = ('post', 'category')
    list_filter = ('category',)
    search_fields = ('post__name_of_post', 'category__name')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'date_and_time', 'rating')
    list_filter = ('date_and_time', 'rating')
    search_fields = ('text_of_comment', 'user__username')