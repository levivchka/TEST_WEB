from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('widgets/new/', views.widget_new_products, name='widget_new_products'),
    path('widgets/top-rated/', views.widget_top_rated, name='widget_top_rated'),
    path('widgets/all/', views.widget_catalog, name='widget_catalog'),
    path('lab6/', views.lab6, name='lab6'),
    path('products/add/', views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('orders/', views.orders, name='orders'),
    path('statistics/', views.statistics, name='statistics'),
    path('add_review/<int:product_id>/', views.add_review, name='add_review'),
    path('reviews/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    # Пример URL с регулярным выражением (re_path) — поиск по ID товара
    re_path(r'^product/(?P<pk>[0-9]+)/$', views.product_detail, name='product_detail_regex'),
]
