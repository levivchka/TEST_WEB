from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalog, name='catalog'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('orders/', views.orders, name='orders'),
    path('statistics/', views.statistics, name='statistics'),
    path('add_review/<int:product_id>/', views.add_review, name='add_review'),
    path('reviews/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
]
