from django.contrib import admin
from .models import Comment, SocialUser, Profile, Like, Post



@admin.register(SocialUser)
class SocialUserAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'birthdate', 'email', 'created_at']
    search_fields = ['first_name', 'email']



@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['username','active', 'user__first_name', 'user__email']
    search_fields = ['username', 'user__first_name', 'user__email', 'user__phone_number']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['profile__username', 'post_title']
    search_fields = ['post_title', 'profile__user__first_name', 'profile__user', 'post_type']


@admin.register(Like)
class Like(admin.ModelAdmin):
    list_display = ['profile', 'post__id','post']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['profile', 'post', 'content', 'created_at']
