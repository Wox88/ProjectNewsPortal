from django.urls import path, include
from django.contrib.auth import views as auth_views
from .views import (
   PostList, PostDetail, PostSearch,
   PostCreate, PostUpdate, PostDelete,
   IndexView, SubscribeListView, UserSubscriptionsView,
)
from .views import upgrade_me
from django.contrib.auth.views import LoginView, LogoutView
from .views import BaseRegisterView
from django.views.decorators.cache import cache_page


urlpatterns = [
   path('', cache_page(60*5)(PostList.as_view()), name='post_list'),
   path('<int:pk>', cache_page(60*5)(PostDetail.as_view()), name='post_detail'),
   path('search/', PostSearch.as_view(), name='post_search'),
   path('create/', PostCreate.as_view(), name='post_create'),
   path('<int:pk>/update/', PostUpdate.as_view(), name='post_update'),
   path('<int:pk>/delete/', PostDelete.as_view(), name='news_delete'),
   path('article/create/', PostCreate.as_view(), name='article_create'),
   path('article/<int:pk>/update/', PostUpdate.as_view(), name='article_update'),
   path('article/<int:pk>/delete/', PostDelete.as_view(), name='article_delete'),
   path('<int:pk>/update/login/', auth_views.LoginView.as_view(
       template_name='login.html',redirect_authenticated_user=True,)),
   path('login/', LoginView.as_view(template_name = 'login.html'), name='login'),
   path('logout/', LogoutView.as_view(template_name = 'logout.html'), name='logout'),
   path('signup/', BaseRegisterView.as_view(template_name = 'signup.html'), name='signup'),
   path('index/', IndexView.as_view(template_name='index.html'), name='index'),
   path('index/upgrade/', upgrade_me, name = 'upgrade'),
   path('subscribers/', SubscribeListView.as_view(), name='list_subscribers'),
   path('subscribe/', UserSubscriptionsView.as_view(), name='subscribe'),
   ]
