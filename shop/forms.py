from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
from shop.models import Products, Category



class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = None


class LoginForm(forms.Form):
    username = forms.CharField(max_length = 100)
    password = forms.CharField(widget = forms.PasswordInput)

class AddproductsForm(forms.ModelForm):
    class Meta:
        model= Products
        fields=['name','description','image','stock','price','category']

class AddcategoryForm(forms.ModelForm):
    class Meta:
        model= Category
        fields="__all__"

class StockForm(forms.ModelForm):
    class Meta:
        model= Products
        fields=['stock']