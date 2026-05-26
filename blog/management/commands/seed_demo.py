from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction
from faker import Faker

from blog.models import (
    Role,
    OrderStatus,
    Category,
    Tag,
    User,
    Product,
    Order,
    OrderItem,
    Review,
    Banner,
    Favorite,
    PriceList,
)


class Command(BaseCommand):
    help = 'Заполнить базу демо-данными (минимум 10 записей в таблицу).'

    @transaction.atomic
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        roles = []
        for name in ['Покупатель', 'Администратор', 'Модератор', 'Менеджер', 'Гость']:
            role, _ = Role.objects.get_or_create(name=name)
            roles.append(role)

        statuses = []
        for name in ['Новый', 'Оплачен', 'В сборке', 'Отправлен', 'Доставлен', 'Отменён']:
            st, _ = OrderStatus.objects.get_or_create(name=name)
            statuses.append(st)

        categories = []
        for i in range(10):
            c, _ = Category.objects.get_or_create(name=f'Категория {i + 1}')
            categories.append(c)

        tag_names = [
            'Манга', 'Фигурка', 'Мерч', 'Косплей', 'Оригинал',
            'Хит', 'Новинка', 'Naruto', 'Genshin', 'Maid',
            'Аниме', 'Коллекция', 'Постер', 'Кружка', 'Брелок',
        ]
        tags = []
        for name in tag_names:
            t, _ = Tag.objects.get_or_create(name=name)
            tags.append(t)

        users = []
        for i in range(10):
            email = f'user{i + 1}@example.com'
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'name': fake.first_name(),
                    'role': roles[i % len(roles)],
                }
            )
            users.append(u)

        products = []
        for i in range(10):
            p, _ = Product.objects.get_or_create(
                name=f'Товар {i + 1}',
                defaults={
                    'name_en': f'Product {i + 1}',
                    'description': fake.text(max_nb_chars=120),
                    'price': (i + 1) * 100,
                    'old_price': (i + 1) * 120 if i % 2 == 0 else None,
                    'stock_quantity': 10 + i,
                    'category': categories[i % len(categories)],
                    'is_active': True,
                }
            )
            product_tags = [
                tags[i % len(tags)],
                tags[(i + 2) % len(tags)],
                tags[(i + 5) % len(tags)],
            ]
            if i % 2 == 0:
                product_tags.append(tags[(i + 7) % len(tags)])
            p.tags.set(product_tags)
            products.append(p)

        # Reviews (10+)
        for i in range(10):
            Review.objects.get_or_create(
                product=products[i % len(products)],
                user=users[i % len(users)],
                defaults={
                    'rating': (i % 5) + 1,
                    'text': fake.sentence(nb_words=10),
                }
            )

        # Orders + OrderItems (10+)
        for i in range(10):
            order, _ = Order.objects.get_or_create(
                user=users[i % len(users)],
                created_at=timezone.now(),
                defaults={
                    'status': statuses[i % len(statuses)],
                    'total_price': 0,
                    'delivery_address': fake.address(),
                }
            )
            # 2 позиции
            total = 0
            for j in range(2):
                pr = products[(i + j) % len(products)]
                qty = 1 + (j % 2)
                OrderItem.objects.create(
                    order=order,
                    product=pr,
                    quantity=qty,
                    price_at_order=pr.price,
                )
                total += pr.price * qty
            order.total_price = total
            order.save(update_fields=['total_price'])

        # Banners (10+)
        now = timezone.now()
        for i in range(10):
            Banner.objects.get_or_create(
                title=f'Баннер {i + 1}',
                defaults={
                    'image_url': f'https://picsum.photos/seed/banner{i + 1}/640/360',
                    'product': products[i % len(products)],
                    'is_active': True,
                    'starts_at': now - timezone.timedelta(days=1),
                    'ends_at': now + timezone.timedelta(days=30),
                }
            )

        # Несколько «свежих» товаров для виджета новинок
        for i in range(5):
            p, _ = Product.objects.get_or_create(
                name=f'Новинка {i + 1}',
                defaults={
                    'name_en': f'New arrival {i + 1}',
                    'description': fake.text(max_nb_chars=80),
                    'price': 500 + i * 50,
                    'stock_quantity': 5,
                    'category': categories[i % len(categories)],
                    'is_active': True,
                },
            )
            Product.objects.filter(pk=p.pk).update(created_at=now)
            p.tags.set([tags[6], tags[1], tags[9]])  # Новинка, Фигурка, Maid

        # Favorites (10+)
        for i in range(10):
            Favorite.objects.get_or_create(
                user=users[i % len(users)],
                product=products[(i + 2) % len(products)],
            )

        # PriceList (10+) — без реальных файлов (для формы/поля достаточно объекта позже)
        # Здесь создаём только "заготовки" через title (file загрузится при необходимости через админку).
        for i in range(10):
            PriceList.objects.get_or_create(title=f'Прайс-лист {i + 1}', defaults={'file': 'pricelists/demo.txt'})

        self.stdout.write(self.style.SUCCESS('Демо-данные созданы/обновлены.'))

