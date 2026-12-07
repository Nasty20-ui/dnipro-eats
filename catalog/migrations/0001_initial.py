
import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]
    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True, verbose_name='Назва')),
            ],
            options={
                'verbose_name': 'Категорія',
                'verbose_name_plural': 'Категорії',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Cuisine',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True, verbose_name='Назва')),
            ],
            options={
                'verbose_name': 'Тип кухні',
                'verbose_name_plural': 'Типи кухні',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Restaurant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200, verbose_name='Назва')),
                ('short_description', models.CharField(max_length=250, verbose_name='Короткий опис')),
                ('description', models.TextField(verbose_name='Повний опис')),
                ('address', models.CharField(max_length=255, verbose_name='Адреса')),
                ('phone', models.CharField(blank=True, max_length=30, verbose_name='Телефон')),
                ('average_check', models.PositiveIntegerField(blank=True, null=True, verbose_name='Середній чек (грн)')),
                ('opening_hours', models.CharField(blank=True, help_text='Наприклад: Пн–Нд 10:00–23:00', max_length=200, verbose_name='Графік роботи')),
                ('main_image', models.ImageField(blank=True, upload_to='restaurants/', verbose_name='Головне фото')),
                ('is_published', models.BooleanField(default=True, verbose_name='Показувати на сайті')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата додавання')),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='restaurants', to='catalog.category', verbose_name='Категорія')),
                ('cuisine', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='restaurants', to='catalog.cuisine', verbose_name='Тип кухні')),
            ],
            options={
                'verbose_name': 'Заклад',
                'verbose_name_plural': 'Заклади',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='RestaurantPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='restaurants/gallery/', verbose_name='Фото')),
                ('order', models.PositiveSmallIntegerField(default=0, verbose_name='Порядок')),
                ('restaurant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='photos', to='catalog.restaurant', verbose_name='Заклад')),
            ],
            options={
                'verbose_name': 'Фото закладу',
                'verbose_name_plural': 'Фото закладів',
                'ordering': ['order'],
            },
        ),
    ]
