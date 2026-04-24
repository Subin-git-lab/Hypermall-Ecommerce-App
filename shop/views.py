from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.views import View
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from shop.forms import LoginForm, SignUpForm, AddproductsForm, AddcategoryForm, StockForm
from shop.models import Category, Products



class Categories(View):
    def get(self, request):
        c=Category.objects.all()
        context={'categories':c}
        return render(request, "categories.html", context)

class Register(View):
    def post(self,request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
        return render(request, "register.html")

    def get(self, request):
        form=SignUpForm()
        context={'form':form}
        return render(request, "register.html", context)

class Login(View):
    def post(self,request):
        form = LoginForm(request.POST)
        if form.is_valid():
            data=form.cleaned_data
            u=data['username']
            p=data['password']
            user=authenticate(request, username=u,password=p)
            if user:
                login(request,user)
                return redirect('categories')
            else:
                messages.error(request,"Username or Password is incorrect")
                return render(request,"login.html",{'form': form})
    def get(self,request):
        form=LoginForm()
        context={'form':form}
        return render(request, "login.html", context)

class Logout(View):
    def get(self,request):
        logout(request)
        return redirect('login')

class Product(View):
    def get(self, request,i):
        c=Category.objects.get(id=i)
        p = Products.objects.filter(category=c)
        context = {
            'products': p,
            'category': c}
        return render(request, 'products.html', context)

class Addproducts(View):
    def post(self,request):
        form = AddproductsForm(request.POST,request.FILES)
        if form.is_valid():
            form.save()
            return redirect('addproducts')
        return render(request, "addproducts.html")
    def get(self,request):
        print("Add products page opened")
        form=AddproductsForm()
        context={'form':form}
        return render(request, "addproducts.html", context)

class Addcategory(View):
    def post(self,request):
        form = AddcategoryForm(request.POST,request.FILES)
        if form.is_valid():
            form.save()
            return redirect('addcategory')
        return render(request, "categories.html")
    def get(self,request):
        form=AddcategoryForm()
        context={'form':form}
        return render(request, "addcategory.html", context)

class ProductDetail(View):
    def get(self, request,i):
        p=Products.objects.get(id=i)
        context={'product':p}
        return render(request,'productdetail.html',context)

class StockUpdate(View):
    def post(self,request,i):
        p = Products.objects.get(id=i)
        form=StockForm(request.POST,request.FILES,instance=p)
        if form.is_valid():
            form.save()
            return redirect('productdetail',i=p.id)
        return render(request,"stockupdate.html")
    def get(self,request,i):
        p=Products.objects.get(id=i)
        form=StockForm(instance=p)
        context={'form':form}
        return render(request,'stockupdate.html',context)


