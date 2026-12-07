from django.test import TestCase
from django.urls import reverse

from .models import Category, Cuisine, Restaurant


class CatalogTestCase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.restaurant_cat = Category.objects.create(name="Ресторан")
        cls.cafe_cat = Category.objects.create(name="Кафе")
        cls.italian = Cuisine.objects.create(name="Італійська")
        cls.asian = Cuisine.objects.create(name="Азійська")

    def make(self, name="Тестовий заклад", **extra):
        data = {
            "name": name,
            "category": self.restaurant_cat,
            "cuisine": self.italian,
            "short_description": "Короткий опис",
            "description": "Повний опис",
            "address": "вулиця Тестова, 1",
        }
        data.update(extra)
        return Restaurant.objects.create(**data)


class CatalogTests(CatalogTestCase):

    def setUp(self):
        self.url = reverse("catalog:restaurant_list")

    def test_catalog_shows_only_published(self):
        self.make("Видимий")
        self.make("Прихований", is_published=False)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Видимий")
        self.assertNotContains(response, "Прихований")

    def test_search_ignores_case_and_shows_message_if_empty(self):
        self.make("DonVito")
        found = self.client.get(self.url, {"q": "donvito"})
        self.assertEqual(found.context["total"], 1)
        empty = self.client.get(self.url, {"q": "qwerty"})
        self.assertEqual(empty.context["total"], 0)
        self.assertContains(empty, "нічого не знайдено")

    def test_filters_work_together_with_search(self):
        self.make("DonVito", category=self.restaurant_cat, cuisine=self.italian)
        self.make("Dao", category=self.restaurant_cat, cuisine=self.asian)
        self.make("Dark Horse", category=self.cafe_cat, cuisine=self.asian)
        response = self.client.get(self.url, {"category": self.cafe_cat.pk})
        self.assertEqual(response.context["total"], 1)
        response = self.client.get(self.url, {"cuisine": self.asian.pk})
        self.assertEqual(response.context["total"], 2)
        response = self.client.get(
            self.url, {"q": "dark", "category": self.cafe_cat.pk, "cuisine": self.asian.pk}
        )
        self.assertEqual(response.context["total"], 1)

    def test_sort_by_price_puts_empty_price_last(self):
        self.make("Alpha", average_check=500)
        self.make("Bravo", average_check=100)
        self.make("Charlie")
        ascending = self.client.get(self.url, {"sort": "price_asc"})
        self.assertEqual(
            [r.name for r in ascending.context["page_obj"]], ["Bravo", "Alpha", "Charlie"]
        )
        descending = self.client.get(self.url, {"sort": "price_desc"})
        self.assertEqual(
            [r.name for r in descending.context["page_obj"]], ["Alpha", "Bravo", "Charlie"]
        )

    def test_pagination(self):
        for i in range(20):
            self.make(f"Заклад {i:02d}")
        first = self.client.get(self.url)
        self.assertEqual(len(first.context["page_obj"]), 9)
        self.assertEqual(first.context["page_obj"].paginator.num_pages, 3)
        last = self.client.get(self.url, {"page": 3})
        self.assertEqual(len(last.context["page_obj"]), 2)

    def test_invalid_parameters_do_not_break_page(self):
        bad_queries = [
            "?category=abc", "?cuisine=9999", "?sort=zzz",
            "?page=abc", "?page=999", "?page=-1",
        ]
        for query in bad_queries:
            with self.subTest(query=query):
                response = self.client.get(self.url + query)
                self.assertEqual(response.status_code, 200)


class DetailTests(CatalogTestCase):

    def test_detail_page_works_without_photo(self):
        restaurant = self.make("DonVito", average_check=800)
        response = self.client.get(reverse("catalog:restaurant_detail", args=[restaurant.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "DonVito")
        self.assertContains(response, "800 грн")
        self.assertContains(response, "Фото відсутнє")

    def test_missing_or_hidden_restaurant_returns_404(self):
        hidden = self.make("Прихований", is_published=False)
        for pk in (hidden.pk, 99999):
            with self.subTest(pk=pk):
                response = self.client.get(reverse("catalog:restaurant_detail", args=[pk]))
                self.assertEqual(response.status_code, 404)


class CrudTests(CatalogTestCase):

    def form_data(self, **extra):
        data = {
            "name": "Новий заклад",
            "category": self.restaurant_cat.pk,
            "cuisine": self.italian.pk,
            "short_description": "Короткий опис",
            "description": "Повний опис",
            "address": "вулиця Нова, 5",
            "is_published": "on",
        }
        data.update(extra)
        return data

    def test_add_restaurant(self):
        add_url = reverse("catalog:restaurant_add")
        self.assertEqual(self.client.get(add_url).status_code, 200)
        response = self.client.post(add_url, self.form_data(), follow=True)
        self.assertEqual(Restaurant.objects.filter(name="Новий заклад").count(), 1)
        self.assertContains(response, "успішно додано")

    def test_add_with_empty_name_is_rejected(self):
        response = self.client.post(
            reverse("catalog:restaurant_add"), self.form_data(name="")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Restaurant.objects.count(), 0)

    def test_edit_restaurant(self):
        restaurant = self.make("Стара назва")
        url = reverse("catalog:restaurant_edit", args=[restaurant.pk])
        response = self.client.post(url, self.form_data(name="Нова назва"))
        self.assertRedirects(
            response, reverse("catalog:restaurant_detail", args=[restaurant.pk])
        )
        restaurant.refresh_from_db()
        self.assertEqual(restaurant.name, "Нова назва")

    def test_delete_restaurant_requires_confirmation(self):
        restaurant = self.make("Для видалення")
        url = reverse("catalog:restaurant_delete", args=[restaurant.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Restaurant.objects.filter(pk=restaurant.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("catalog:restaurant_list"))
        self.assertFalse(Restaurant.objects.filter(pk=restaurant.pk).exists())