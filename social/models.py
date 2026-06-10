from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.utils import timezone
from datetime import date
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower

# Create your models here.

class SocialUser(models.Model):
    id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    password = models.CharField(max_length=8)
    birthdate = models.DateField(null=False, default=date(2003, 1, 1))
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            UniqueConstraint(
                Lower('email'),
                name = "socialuser_email_case_insensitive_unique",
                violation_error_message="email already exists (case insensitive match)"
                ),

        ]

    def __str__(self):
        return f"user : {self.first_name} - {self.last_name}"

class Profile(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50)
    user = models.OneToOneField(SocialUser, on_delete=models.CASCADE)
    active = models.BooleanField(default=False)
    image = models.ImageField(blank=True, default=None)
    follows = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="followers",
    )

    class Meta:
        constraints = [
            UniqueConstraint(
            'id',
            name="profile_id_unique",
            violation_error_message="current user already has an account"
            ),
            UniqueConstraint(
                'username',
                name="profile_username_case_sensitive_unique",
                violation_error_message="username already exists" 
            )
        ]

    def __str__(self):
        return f"{self.user.first_name}'s profile "




class Post(models.Model):
    id = models.AutoField(primary_key=True)
    post_types = [("normal", "Normal"), ("survey", "Survey"), ("election", "Election")]
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    post_type = models.CharField(max_length=50, default="normal", choices=post_types)
    post_title = models.CharField(max_length=255)
    post_text = models.TextField(blank=True)
    post_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"post | {self.post_title}"
    
    @property
    def like_count(self):
        return self.likes.count()
    
    @property
    def comment_count(self):
        self.comments.count.count()


class Like(models.Model):
    id = models.AutoField(primary_key=True)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['profile', 'post'], name='unique_like')
        ]

        indexes = [
            models.Index(fields=['profile', 'post'])
        ]


class Comment(models.Model):
    id = models.AutoField(primary_key=True)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    content = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(fields=['profile', 'post'], name="unique_comment")
        ]

        indexes = [
                models.Index(fields=['profile', 'post'])
            ]