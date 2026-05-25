# Отчёт: лабораторная работа «Главная страница» — NEKO

## 1. Цель сайта

**NEKO** — интернет-магазин аниме-товаров (фигурки, манга, мерч). Пользователь быстро узнаёт новинки, видит популярные позиции и находит товар через поиск или навигацию по категориям.

## 2. Три задачи главной страницы

| № | Задача | Виджет |
|---|--------|--------|
| 1 | Узнать последние новинки за неделю | «Новинки (7 дней)» |
| 2 | Увидеть популярные товары по отзывам | «Топ по рейтингу» |
| 3 | Ориентироваться в каталоге (категории, теги, акции) | «Категории и теги» + «Баннеры и акции» |

Дополнительно: **поиск** в шапке сайта (поле + кнопка «Найти»).

## 3. Виджеты (структура по заданию)

Каждый виджет содержит:

1. **Заголовок** блока  
2. **Нумерованный top-N** (до 5 позиций) с кликабельными названиями  
3. **Ссылку «все →»** на отдельную страницу  
4. **Компактную карточку**: миниатюра, название RU/EN, дата, цена, кнопка «В избранное» (заглушка; в БД есть модель `Favorite`)

Страницы виджетов:

- `/widgets/new/` — все новинки  
- `/widgets/top-rated/` — полный топ  
- `/widgets/all/` — каталог товаров  

## 4. Таблицы на главной (≥ 3)

| Таблица | Где выводится |
|---------|----------------|
| `Product` | Новинки, топ, поиск, баннеры (через FK) |
| `Review` | Агрегация рейтинга в виджете «Топ» |
| `Category` | Виджет «Категории» |
| `Tag` | Виджет «Теги» |
| `Banner` | Виджет «Баннеры и акции» |

## 5. Примеры QuerySet (разные типы)

Файл: `blog/views.py`, функция `home()`.

### 5.1. `filter()` + `order_by()` — новинки

```python
new_products = Product.objects.filter(
    is_active=True,
    created_at__gte=week_ago,
).select_related('category').order_by('-created_at')[:5]
```

### 5.2. `annotate()` + агрегаты `Avg`, `Count` — топ по рейтингу

```python
top_rated = Product.objects.filter(is_active=True).annotate(
    avg_rating=Avg('reviews__rating'),
    review_count=Count('reviews'),
).order_by('-avg_rating', '-review_count', 'name')[:5]
```

### 5.3. `all()` — категории

```python
categories = Category.objects.all().order_by('name')[:10]
```

### 5.4. `distinct()` — теги

```python
tags = Tag.objects.all().order_by('name').distinct()[:15]
```

### 5.5. `exclude()` + `filter()` — активные баннеры

```python
active_banners = Banner.objects.filter(
    is_active=True,
    starts_at__lte=now,
).exclude(
    ends_at__lt=now,
).select_related('product').order_by('-starts_at')[:5]
```

### 5.6. `aggregate()` + `Count` — счётчик на складе

```python
active_products_total = Product.objects.filter(
    is_active=True,
).aggregate(total=Count('id'))['total']
```

### 5.7. `get()` — карточка товара

```python
product = get_object_or_404(Product, pk=pk)  # внутри используется get()
```

### 5.8. Поиск — `filter()` + `Q` + `distinct()`

```python
search_results = Product.objects.filter(is_active=True).filter(
    models.Q(name__icontains=q) |
    models.Q(name_en__icontains=q) |
    models.Q(description__icontains=q) |
    models.Q(category__name__icontains=q) |
    models.Q(tags__name__icontains=q),
).distinct().order_by('-created_at')[:20]
```

## 6. Наполнение БД (≥ 10 записей в таблице)

```bash
py manage.py seed_demo
```

Команда создаёт данные для: `Role`, `OrderStatus`, `Category`, `Tag`, `User`, `Product`, `Review`, `Order`, `OrderItem`, `Banner`, `Favorite`, `PriceList`.

## 7. Поиск

- Поле и кнопка «Найти» в navbar (`blog/templates/blog/base.html`)  
- GET-параметр `q`, обработка в `home()`  
- Результаты на той же главной странице в блоке «Результаты поиска»

## 8. Соответствие макету Figma (для ППИ)

После передачи макета (ссылка или скриншоты) сверяются:

- сетка и расположение виджетов;  
- цвета, шрифты, отступы;  
- тексты кнопок и заголовков.

Текущая вёрстка — тёмная тема NEKO (Bootstrap 5 + `blog/static/blog/css/neko.css`). При наличии Figma стили подгоняются под Dev Mode / экспорт.

## 9. Запуск для демонстрации

```bash
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Открыть: http://127.0.0.1:8000/
