from django.shortcuts import render


def login(request):


    context: dict[str, str] = {
        'title': 'Home',
        'content': 'Авторизация',
    }

    return render(request, 'users\\login.html', context)
def register(request):


    context: dict[str, str] = {
        'title': 'Home',
        'content': 'Регистрация',
    }

    return render(request, 'users\\register.html', context)
def profile(request):


    context: dict[str, str] = {
        'title': 'Home',
        'content': 'Mood reader - Профиль',
    }

    return render(request, 'users\\profile.html', context)


def logout(request):
    pass
