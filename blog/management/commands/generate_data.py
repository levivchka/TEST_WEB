import random

from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker

from blog.models import (
    Banner,
    Category,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    Review,
    Role,
    Tag,
    User,
)

fake = Faker('ru_RU')


class Command(BaseCommand):
    help = 'Генерирует тестовые данные для NEKO Shop'

    def handle(self, *args, **kwargs):

        self.stdout.write('Создаю справочники...')

        role_user, _ = Role.objects.get_or_create(name='user')
        Role.objects.get_or_create(name='admin')

        statuses = [
            'Новый',
            'В обработке',
            'Доставляется',
            'Выполнен',
            'Отменён',
        ]
        status_objects = []
        for s in statuses:
            obj, _ = OrderStatus.objects.get_or_create(name=s)
            status_objects.append(obj)

        categories_data = ['Манга', 'Фигурки', 'Мерч', 'Аксессуары']
        category_objects = []
        for c in categories_data:
            obj, _ = Category.objects.get_or_create(name=c)
            category_objects.append(obj)

        tags_data = [
            'Новинка',
            'Хит продаж',
            'Скидка',
            'Лимитированное',
            '18+',
        ]
        tag_objects = []
        for t in tags_data:
            obj, _ = Tag.objects.get_or_create(name=t)
            tag_objects.append(obj)

        self.stdout.write('Создаю пользователей...')

        user_objects = []
        for _ in range(20):
            user = User.objects.create(
                email=fake.unique.email(),
                name=fake.name(),
                role=role_user,
            )
            user_objects.append(user)

        self.stdout.write('Создаю товары...')

        anime_names = [
            'Манга Наруто том',
            'Манга Блич том',
            'Манга One Piece том',
            'Фигурка Наруто',
            'Фигурка Сакуры',
            'Кружка NEKO',
            'Значок аниме',
            'Постер Атака титанов',
            'Худи с принтом',
            'Рюкзак аниме',
        ]

        product_objects = []
        for i in range(30):
            name = f'{random.choice(anime_names)} {random.randint(1, 20)}'
            price = random.randint(200, 3000)
            has_discount = random.random() > 0.5
            old_price = price + random.randint(100, 500) if has_discount else None

            product = Product.objects.create(
                name=name,
                description=fake.text(max_nb_chars=200),
                price=price,
                old_price=old_price,
                stock_quantity=random.randint(0, 50),
                category=random.choice(category_objects),
                is_active=random.random() > 0.1,
            )
            product.tags.set(
                random.sample(tag_objects, random.randint(0, 3))
            )
            product_objects.append(product)

        self.stdout.write('Создаю баннеры...')

        banner_titles = [
            'Снова в продаже',
            'Мерч уже в наличии',
            'Новинки этой недели',
            'Хиты продаж',
        ]
        for title in banner_titles:
            Banner.objects.get_or_create(
                title=title,
                defaults={
                    'product': random.choice(product_objects),
                    'is_active': True,
                    'starts_at': timezone.now(),
                    'ends_at': timezone.now() + timezone.timedelta(days=30),
                },
            )

        self.stdout.write('Создаю заказы...')

        for _ in range(15):
            order = Order.objects.create(
                user=random.choice(user_objects),
                status=random.choice(status_objects),
                total_price=0,
                delivery_address=fake.address(),
            )

            total = 0
            for _ in range(random.randint(1, 5)):
                product = random.choice(product_objects)
                quantity = random.randint(1, 3)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price_at_order=product.price,
                )
                total += product.price * quantity

            order.total_price = total
            order.save()

        self.stdout.write('Создаю отзывы...')

        for _ in range(40):
            Review.objects.create(
                product=random.choice(product_objects),
                user=random.choice(user_objects),
                rating=random.randint(1, 5),
                text=fake.text(max_nb_chars=150),
            )

        self.stdout.write(self.style.SUCCESS('Готово! Все данные созданы.'))