from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UserChangeForm
from django.core.validators import RegexValidator

from users.models import User


class UserLoginForm(AuthenticationForm):
    username = forms.CharField()
    password = forms.CharField()
    class Meta:
        model = User
        fields = ['username', 'password']

class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField()
    username = forms.CharField()  # email
    password1 = forms.CharField()
    password2 = forms.CharField()

    class Meta:
        model = User
        fields = (
            'first_name',
            'username',
            'password1',
            'password2',
        )
    
class ProfileForm(UserChangeForm):
    avatar = forms.ImageField(required=False, label='Аватар')
    first_name = forms.CharField(required=False, label='Имя')
    username = forms.CharField(required=True, label='Email')
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False, label='О себе')
    push_notifications = forms.BooleanField(required=False, label='Push-уведомления')
    email_newsletter = forms.BooleanField(required=False, label='Email-рассылка')

    class Meta:
        model = User
        fields = (
            'avatar',
            'first_name',
            'username',
            'bio',
            'push_notifications',
            'email_newsletter',
        )