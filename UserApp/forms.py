from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.forms.widgets import TextInput, PasswordInput


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=TextInput(attrs={'class': 'validate', 'placeholder': 'Username'}))
    password = forms.CharField(widget=PasswordInput(attrs={'placeholder': 'Password'}), strip=False)
