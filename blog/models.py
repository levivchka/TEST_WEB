# models.py
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'


class OrderStatus(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Статус заказа'
        verbose_name_plural = 'Статусы заказов'


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='subcategories',
        verbose_name='Родительская категория'
    )

    def __str__(self):
        return f'{self.parent} → {self.name}' if self.parent else self.name

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Тег')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

class User(models.Model):
    email = models.EmailField(unique=True, verbose_name='Email')
    name = models.CharField(max_length=100, blank=True, verbose_name='Имя')
    role = models.ForeignKey(
        Role, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Роль'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    def __str__(self):
        return f'{self.name} ({self.email})'

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'


class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    old_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        verbose_name='Старая цена'
    )
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name='Остаток')
    image_url = models.URLField(blank=True, verbose_name='Фото (ссылка)')
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Категория'
    )
    tags = models.ManyToManyField(
        Tag, blank=True,
        verbose_name='Теги'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    status = models.ForeignKey(
        OrderStatus, on_delete=models.SET_NULL,
        null=True, verbose_name='Статус'
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name='Итоговая сумма'
    )
    delivery_address = models.TextField(blank=True, verbose_name='Адрес доставки')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return f'Заказ #{self.pk} — {self.user}'

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ'
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.PositiveIntegerField(verbose_name='Количество')
    price_at_order = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name='Цена на момент заказа'
    )

    def __str__(self):
        return f'{self.product.name} × {self.quantity}'

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'


class Review(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Товар'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    rating = models.PositiveSmallIntegerField(verbose_name='Оценка (1-5)')
    text = models.TextField(blank=True, verbose_name='Текст отзыва')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата')

    def __str__(self):
        return f'{self.user} → {self.product} — {self.rating}★'

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'


class Banner(models.Model):
    title = models.CharField(max_length=200, blank=True, verbose_name='Заголовок')
    image_url = models.URLField(blank=True, verbose_name='Фото (ссылка)')
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Рекламируемый товар'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активен')

    def __str__(self):
        return self.title or f'Баннер #{self.pk}'

    class Meta:
        verbose_name = 'Баннер'
        verbose_name_plural = 'Баннеры'