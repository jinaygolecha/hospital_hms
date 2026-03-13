"""URLs for accounts app."""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.LoginViewCustom.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('login/redirect/', views.login_redirect, name='login_redirect'),
]
