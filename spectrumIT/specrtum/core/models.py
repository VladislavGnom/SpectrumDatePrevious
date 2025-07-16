from datetime import date
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from core.utils.db_utils import create_slug_field_between_two_users


# User = settings.AUTH_USER_MODEL
class User(AbstractUser):
    class GenderChoices(models.TextChoices):
        MALE = 'male', 'Мужской'
        FEMALE = 'female', 'Женский'
        ANOTHER = 'another', 'Другой'

    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    age = models.PositiveIntegerField()
    phone = models.CharField(max_length=20, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=GenderChoices.choices,
        default=GenderChoices.MALE
    )
    # location = models.PointField(geography=True, blank=True, null=True)
    interests = models.ManyToManyField('Interest', blank=True)
    is_verified = models.BooleanField(default=False)
    
    def str(self):
        return self.username

    # def save(self, *args, **kwargs):
    #     self.birthdate = timezone.make_aware(self.birthdate)
    #     today = timezone.make_aware(timezone.now())
    #     age = today.year - self.birthdate.year - ((today.month, today.day) < (self.birthdate.month, self.birthdate.day))
    #     self.age = age
    #     super().save(*args, **kwargs)


class ChatRoom(models.Model):
    name = models.CharField(max_length=255, unique=True)
    participants = models.ManyToManyField(User, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)


class Message(models.Model):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']


class UserMessageStorage(models.Model):
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_messages')
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def str(self):
        return self.target_user
    

class UserLikedStatusStorage(models.Model):
    initiator_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_initiator_user')
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_target_user')
    users_search_slug = models.SlugField()
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        unique_together = ['initiator_user', 'target_user']

    def str(self):
        return self.target_user
    
    @staticmethod
    def is_approved(self):
        ...

    def save(self, *args, **kwargs):
        self.users_search_slug = create_slug_field_between_two_users(self.initiator_user, self.target_user)
        super().save(*args, **kwargs)


    

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField()
    image = models.ImageField(upload_to='posts/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
    
    def str(self):
        return f"Post by {self.author.username}"
    

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def str(self):
        return f"Comment by {self.author.username} on {self.post.id}"


class Like(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('post', 'user')
    
    def str(self):
        return f"Like by {self.user.username} on {self.post.id}"
    

class Swipe(models.Model):
    swiper = models.ForeignKey(User, on_delete=models.CASCADE, related_name='swipes_made')
    swiped_on = models.ForeignKey(User, on_delete=models.CASCADE, related_name='swipes_received')
    liked = models.BooleanField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('swiper', 'swiped_on')

    def __str__(self):
        return f"{self.swiper} {self.swiped_on} ({'like' if self.liked else 'dislike'})"



