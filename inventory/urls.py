from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('categories/', views.category_list_view, name='category_list'),
    path('categories/add/', views.category_add_view, name='category_add'),
    path('categories/edit/<int:id>/', views.category_edit_view, name='category_edit'),
    path('categories/delete/<int:id>/', views.category_delete_view, name='category_delete'),
    path('products/', views.product_list_view, name='product_list'),
    path('products/add/', views.product_add_view, name='product_add'),
    path('products/edit/<int:id>/', views.product_edit_view, name='product_edit'),
    path('products/<int:id>/', views.product_detail_view, name='product_detail'),
    path('products/delete/<int:id>/', views.product_delete_view, name='product_delete'),
    path('stock-in/', views.stock_in_view, name='stock_in'),
    path('stock-out/', views.stock_out_view, name='stock_out'),
    path('transactions/', views.transaction_list_view, name='transaction_list'),
]