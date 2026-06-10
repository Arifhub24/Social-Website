from django.urls import path
from .views import *


urlpatterns = [
    path("", home_view, name="home"),
    path("create_user", create_user, name="create_user"),
    path("create_profile", create_profile, name="create_profile"),
    path('create_post', create_post, name="create_post"),
    path("like_post", like_post, name="like_post"),
    path("comment_post", create_comment, name="comment_post"),

    # get urls
    path("get_profile", get_profile, name="get_profile"),
    path("get_user", get_user, name="get_user"),    
    path("get_post", get_post, name="get_post"),

    # get all
    path("get_all_objects", get_all_objects, name="get_all_objects"),

]