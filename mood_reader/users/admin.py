from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, SearchHistory

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('avatar', 'bio', 'push_notifications', 'email_newsletter')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {'fields': ('avatar', 'bio', 'push_notifications', 'email_newsletter')}),
    )

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'mood', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'mood')