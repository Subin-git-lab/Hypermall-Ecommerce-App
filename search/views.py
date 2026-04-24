from django.db.models import Q
from django.shortcuts import render,redirect
from shop.models import Products
from django.views import View


class Search(View):
    def get(self, request):
        query = request.GET['q']
        print(query)
        p = Products.objects.filter(Q(name__icontains=query)  |
                              Q(description__icontains=query) |
                              Q(price__icontains=query))
        context = {'products': p}
        return render(request, 'search.html', context)
