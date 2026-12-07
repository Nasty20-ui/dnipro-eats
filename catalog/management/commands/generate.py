from pathlib import Path
import random
import uuid

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db.models import Q
from faker import Faker

from catalog.models import Category, Cuisine, Restaurant, RestaurantPhoto

DEMO_PREFIX = "demo_"
OLD_MARK = "[ТЕСТ]"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
IMAGES_DIR = Path(__file__).resolve().parents[2] / "management" / "seed_images"
GALLERY_SIZE = 0
CATEGORIES = ["Ресторан", "Кафе"]
CUISINES = [
    "Італійська", "Українська", "Азійська", "Грузинська",
    "Європейська", "Середземноморська", "Німецька",
    "Мексиканська", "Кава та десерти",
]
NAME_PREFIXES = {
    "Ресторан": ["Ресторан", "Бістро"],
    "Кафе": ["Кафе", "Кав'ярня", "Паб"],
}
STREET_TYPES = (
    "вулиця", "вул.", "проспект", "просп.", "бульвар", "бул.", "провулок",
    "пров.", "набережна", "площа", "шосе", "узвіз", "проїзд", "тупик", "алея",
)
SHORT_TEXTS = [
    "Затишний заклад у центрі міста з приємною атмосферою.",
    "Місце для зустрічей з друзями та сімейних вечерь.",
    "Смачні страви та привітний персонал.",
    "Сучасний інтер'єр і різноманітне меню на будь-який смак.",
    "Домашня атмосфера та авторські страви від шефа.",
]
LONG_PARTS = [
    "У закладі приємна атмосфера і уважний персонал.",
    "У меню є страви на будь-який смак, а також сезонні новинки.",
    "Гостям пропонують свіжі десерти та великий вибір напоїв.",
    "Зручно прийти як компанією, так і на романтичну вечерю.",
    "Інтер'єр поєднує сучасний дизайн і затишні деталі.",
    "Заклад підходить для сімейних обідів та зустрічей з друзями.",
    "Страви готують зі свіжих продуктів за авторськими рецептами.",
    "Для найменших гостей передбачено дитяче меню.",
    "Влітку працює літній майданчик на свіжому повітрі.",
    "Бармени готують класичні та авторські напої.",
    "У закладі можна святкувати дні народження та інші події.",
    "Столик зручно обрати заздалегідь, особливо у вихідні.",
]
def load_seed_images(folder: Path) -> list[Path]:
    if not folder.exists():
        return []
    return [
        path for path in sorted(folder.iterdir())
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]
def make_address(fake: Faker) -> str:
    street = fake.street_name()
    if not street.lower().startswith(STREET_TYPES):
        street = f"вулиця {street}"
    return f"{street}, {random.randint(1, 120)}"

def make_file(image_path: Path) -> tuple[str, ContentFile]:
    name = f"{DEMO_PREFIX}{uuid.uuid4().hex[:8]}{image_path.suffix.lower()}"
    return name, ContentFile(image_path.read_bytes())


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument(
            "count", nargs="?", type=int, default=10,
        )
        parser.add_argument(
            "--clear", action="store_true",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            demo = Restaurant.objects.filter(
                Q(short_description__startswith=OLD_MARK)
                | Q(main_image__startswith=f"restaurants/{DEMO_PREFIX}")
            )
            items = list(demo)
            for restaurant in items:
                for photo in restaurant.photos.all():
                    photo.image.delete(save=False)
                restaurant.main_image.delete(save=False)
                restaurant.delete()
            self.stdout.write(self.style.SUCCESS(f"Видалено тестових закладів: {len(items)}"))
            return
        image_files = load_seed_images(IMAGES_DIR)
        if not image_files:
            self.stderr.write(
                self.style.ERROR(f"Не знайдено картинок у папці: {IMAGES_DIR}")
            )
            return

        count = options["count"]
        fake = Faker("uk_UA")
        for name in CATEGORIES:
            Category.objects.get_or_create(name=name)
        for name in CUISINES:
            Cuisine.objects.get_or_create(name=name)

        categories = list(Category.objects.all())
        cuisines = list(Cuisine.objects.all())

        hours = ["Пн–Нд 10:00–22:00", "Пн–Пт 09:00–21:00", "Щодня 11:00–23:00"]

        for _ in range(count):
            main_image = random.choice(image_files)
            main_name, main_content = make_file(main_image)

            category = random.choice(categories)
            prefixes = NAME_PREFIXES.get(category.name, ["Заклад"])

            restaurant = Restaurant(
                name=f"{random.choice(prefixes)} «{fake.last_name()}»",
                category=category,
                cuisine=random.choice(cuisines),
                short_description=random.choice(SHORT_TEXTS),
                description=" ".join(random.sample(LONG_PARTS, 9)),
                address=make_address(fake),
                phone=fake.phone_number(),
                average_check=random.randrange(150, 1501, 50),
                opening_hours=random.choice(hours),
            )
            restaurant.main_image.save(main_name, main_content, save=False)
            restaurant.save()

            others = [path for path in image_files if path != main_image]
            for order, path in enumerate(random.sample(others, min(GALLERY_SIZE, len(others)))):
                photo_name, photo_content = make_file(path)
                photo = RestaurantPhoto(restaurant=restaurant, order=order)
                photo.image.save(photo_name, photo_content, save=True)

        self.stdout.write(self.style.SUCCESS(f"Створено тестових закладів: {count}"))