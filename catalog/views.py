from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator
from django.db.models import F
from django.shortcuts import get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, UpdateView

from .forms import RestaurantFilterForm, RestaurantForm
from .models import Restaurant

PAGE_SIZE = 9

SORT_ORDER = {
    "name": ["name"],
    "price_asc": [F("average_check").asc(nulls_last=True), "name"],
    "price_desc": [F("average_check").desc(nulls_last=True), "name"],
}




def restaurant_list(request):
    form = RestaurantFilterForm(request.GET)
    form.is_valid()
    data = form.cleaned_data

    restaurants = Restaurant.objects.filter(is_published=True).select_related(
        "category", "cuisine"
    )

    q = data.get("q")
    if q:
        restaurants = restaurants.filter(name__icontains=q)

    category = data.get("category")
    if category:
        restaurants = restaurants.filter(category=category)

    cuisine = data.get("cuisine")
    if cuisine:
        restaurants = restaurants.filter(cuisine=cuisine)

    sort = data.get("sort") or "name"
    restaurants = restaurants.order_by(*SORT_ORDER[sort])

    paginator = Paginator(restaurants, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get("page"))
    page_range = list(
        paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1)
    )

    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "form": form,
        "page_obj": page_obj,
        "page_range": page_range,
        "ellipsis": paginator.ELLIPSIS,
        "total": paginator.count,
        "querystring": params.urlencode(),
        "filters_active": bool(q or category or cuisine),
    }
    return render(request, "catalog/restaurant_list.html", context)


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(
        Restaurant.objects.select_related("category", "cuisine"),
        pk=pk,
        is_published=True,
    )
    return render(request, "catalog/restaurant_detail.html", {"restaurant": restaurant})


def about(request):
    return render(request, "catalog/about.html")


class RestaurantFormMixin(SuccessMessageMixin):


    model = Restaurant
    form_class = RestaurantForm
    template_name = "catalog/restaurant_form.html"

    def get_success_url(self):

        if self.object.is_published:
            return reverse("catalog:restaurant_detail", args=[self.object.pk])
        return reverse("catalog:restaurant_list")


class RestaurantCreateView(RestaurantFormMixin, CreateView):
    success_message = "Заклад «%(name)s» успішно додано."


class RestaurantUpdateView(RestaurantFormMixin, UpdateView):
    success_message = "Зміни в закладі «%(name)s» збережено."


class RestaurantDeleteView(DeleteView):
    model = Restaurant
    template_name = "catalog/restaurant_confirm_delete.html"
    success_url = reverse_lazy("catalog:restaurant_list")

    def form_valid(self, form):
        messages.success(self.request, f"Заклад «{self.object.name}» видалено.")
        return super().form_valid(form)