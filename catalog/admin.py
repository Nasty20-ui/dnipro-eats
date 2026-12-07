from django.contrib import admin

from .models import Category, Cuisine, Restaurant, RestaurantPhoto


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Cuisine)
class CuisineAdmin(admin.ModelAdmin):
    search_fields = ["name"]


class RestaurantPhotoInline(admin.TabularInline):

    model = RestaurantPhoto
    extra = 1

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):

    list_display = [
        "name", "category", "cuisine", "address", "average_check", "is_published",
    ]
    list_filter = ["category", "cuisine", "is_published"]
    search_fields = ["name", "address"]
    list_editable = ["is_published"]
    list_select_related = ["category", "cuisine"]
    inlines = [RestaurantPhotoInline]