from django.db import models


class Category(models.Model):
    name = models.CharField("Назва", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Cuisine(models.Model):

    name = models.CharField("Назва", max_length=100, unique=True)

    class Meta:
        verbose_name = "Тип кухні"
        verbose_name_plural = "Типи кухні"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Restaurant(models.Model):

    name = models.CharField("Назва", max_length=200)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="restaurants",
        verbose_name="Категорія",
    )
    cuisine = models.ForeignKey(
        Cuisine,
        on_delete=models.PROTECT,
        related_name="restaurants",
        verbose_name="Тип кухні",
    )

    short_description = models.CharField("Короткий опис", max_length=250)
    description = models.TextField("Повний опис")
    address = models.CharField("Адреса", max_length=255)

    phone = models.CharField("Телефон", max_length=30, blank=True)


    average_check = models.PositiveIntegerField(
        "Середній чек (грн)", null=True, blank=True
    )
    opening_hours = models.CharField(
        "Графік роботи", max_length=200, blank=True,
        help_text="Наприклад: Пн–Нд 10:00–23:00",
    )


    main_image = models.ImageField(
        "Головне фото", upload_to="restaurants/", blank=True
    )

    is_published = models.BooleanField("Показувати на сайті", default=True)


    created_at = models.DateTimeField("Дата додавання", auto_now_add=True)

    class Meta:
        verbose_name = "Заклад"
        verbose_name_plural = "Заклади"
        ordering = ["name"]

    def __str__(self):
        return self.name


class RestaurantPhoto(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="photos",
        verbose_name="Заклад",
    )
    image = models.ImageField("Фото", upload_to="restaurants/gallery/")
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Фото закладу"
        verbose_name_plural = "Фото закладів"
        ordering = ["order"]

    def __str__(self):
        return f"Фото: {self.restaurant.name}"