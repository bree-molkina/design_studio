from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('cabinet/', views.cabinet_view, name='cabinet'),
    path('create-application/', views.create_application_view, name='application_create'),
    path('delete-application/<int:pk>/', views.delete_application_view, name='application_delete'),
    path('admin-panel/', views.admin_panel_view, name='admin_panel'),
    path('admin-panel/change-status/<int:pk>/', views.admin_change_status_view, name='admin_change_status'),
    path('admin-panel/category/add/', views.admin_add_category_view, name='category_add'),
    path('admin-panel/category/delete/<int:pk>/', views.admin_delete_category_view, name='category_delete'),
]
