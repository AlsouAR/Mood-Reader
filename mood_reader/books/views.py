from django.shortcuts import render

# Create your views here.
def results(request):


    context: dict[str, str] = {
        'title': 'Books',
        'content': 'Результаты поиска',
    }

    return render(request, 'books\\results.html', context)