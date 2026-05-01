from django.shortcuts import render

# Create your views here.
def index(request):


    context: dict[str, str] = {
        'title': 'Home',
        'content': 'Mood reader - Главная',
    }

    return render(request, 'main\index\index.html', context)
