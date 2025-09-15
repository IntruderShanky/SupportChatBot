"""
URL configuration for SupportChat project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
import HomeApp.views as home_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_views.main_home_view, name='MainHomePage'),
    path("get_response/", home_views.get_response, name="get_response"),
    path("upload_pdf/", home_views.upload_pdf, name="upload_pdf"),
]
