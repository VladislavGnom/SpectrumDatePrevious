from django.contrib import admin
from core.models import User, UserMessageStorage

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'first_name', 'last_name', 'age']

@admin.register(UserMessageStorage)
class UserMessageStorageAdmin(admin.ModelAdmin):
    list_display = ('target_user', 'message', 'created_at')
    