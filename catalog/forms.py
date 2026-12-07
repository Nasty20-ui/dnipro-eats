from django import forms

from .models import Category, Cuisine, Restaurant

SORT_CHOICES = [
    ("name", "За назвою"),
    ("price_asc", "Середній чек: від меншого"),
    ("price_desc", "Середній чек: від більшого"),
]


class RestaurantFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Пошук за назвою...",
        }),
    )

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Усі категорії",
        widget=forms.Select(attrs={"class": "form-select", "onchange": "this.form.submit()"}),
    )

    cuisine = forms.ModelChoiceField(
        queryset=Cuisine.objects.all(),
        required=False,
        empty_label="Усі кухні",
        widget=forms.Select(attrs={"class": "form-select", "onchange": "this.form.submit()"}),
    )

    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "onchange": "this.form.submit()"}),
    )


class RestaurantForm(forms.ModelForm):

    class Meta:
        model = Restaurant
        fields = [
            "name", "category", "cuisine", "short_description", "description",
            "address", "phone", "average_check", "opening_hours",
            "main_image", "is_published",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Оберіть категорію"
        self.fields["cuisine"].empty_label = "Оберіть тип кухні"

        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            else:
                widget.attrs["class"] = "form-control"