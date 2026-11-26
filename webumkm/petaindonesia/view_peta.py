from django.shortcuts import render


def petadua(request):
    return render(request, 'petaindonesia/petadua.html')