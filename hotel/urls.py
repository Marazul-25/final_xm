from django.urls import path
from . import views

urlpatterns = [
    path('hotel/<int:pk>/', views.hotel_detail, name='hotel_detail'),
    path('<int:pk>/', views.hotel_detail, name='hotel_detail'),
    path('<int:pk>/', views.hotel_detail, name='hotel_detail'),
    path('<int:hotel_id>/book/', views.book_hotel, name='book_hotel'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
urlpatterns += [
    path('<int:hotel_id>/review/add/', views.add_review, name='add_review'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    
]
