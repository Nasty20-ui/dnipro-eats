from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.restaurant_list, name="restaurant_list"),
    path("restaurant/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("about/", views.about, name="about"),

    path("restaurant/add/", views.RestaurantCreateView.as_view(), name="restaurant_add"),
    path("restaurant/<int:pk>/edit/", views.RestaurantUpdateView.as_view(), name="restaurant_edit"),
    path("restaurant/<int:pk>/delete/", views.RestaurantDeleteView.as_view(), name="restaurant_delete"),
]