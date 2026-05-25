from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db.models import Avg, Count, Sum
from django.contrib import messages
from django.db import models

from .models import Product, Order, Banner, Review, User, Category, Tag
from .forms import ReviewForm


def lab6(request):
    contains_term = request.GET.get('q', 'a')
    test_title = 'TEST_LAB6'
    test_qs = Banner.objects.filter(title=test_title)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create_test_banner':
            obj, created = Banner.objects.get_or_create(
                title=test_title,
                defaults={
                    'image_url': 'https://example.com/test-banner.jpg',
                    'is_active': True,
                    'starts_at': timezone.now(),
                }
            )
            if created:
                messages.success(request, 'Создан тестовый баннер TEST_LAB6.')
            else:
                messages.info(request, 'Тестовый баннер TEST_LAB6 уже существует.')

        elif action == 'update_test_banner':
            updated = test_qs.update(is_active=False)
            if updated:
                messages.success(request, f'update(): обновлено строк: {updated} (is_active=False).')
            else:
                messages.warning(request, 'update(): нечего обновлять — сначала создай TEST_LAB6.')

        elif action == 'delete_test_banner':
            deleted_count, _ = test_qs.delete()
            if deleted_count:
                messages.success(request, f'delete(): удалено строк: {deleted_count}.')
            else:
                messages.warning(request, 'delete(): нечего удалять — TEST_LAB6 не найден.')

        return redirect('lab6')

    name_contains_count = Product.objects.filter(name__contains=contains_term).count()
    name_icontains_count = Product.objects.filter(name__icontains=contains_term).count()

    has_products = Product.objects.exists()

    product_values = list(Product.objects.values('id', 'name', 'price').order_by('id')[:10])
    product_names = list(Product.objects.values_list('name', flat=True).order_by('id')[:10])

    banner_urls = list(
        Banner.objects.exclude(image_url='').values_list('image_url', flat=True).order_by('id')[:10]
    )

    test_banner = test_qs.order_by('-id').first()
    test_banner_exists = test_qs.exists()
    test_banner_active_count = test_qs.filter(is_active=True).count()

    return render(request, 'blog/lab6.html', {
        'contains_term': contains_term,
        'name_contains_count': name_contains_count,
        'name_icontains_count': name_icontains_count,
        'has_products': has_products,
        'product_values': product_values,
        'product_names': product_names,
        'banner_urls': banner_urls,
        'test_title': test_title,
        'test_banner': test_banner,
        'test_banner_exists': test_banner_exists,
        'test_banner_active_count': test_banner_active_count,
    })


def catalog(request):
    products = Product.product_manager.active().select_related('category').filter(
        stock_quantity__gt=0,
    ).exclude(
        category__name='Аксессуары',
    ).order_by('price')

    week_ago = timezone.now() - timezone.timedelta(days=7)
    new_products = Product.objects.filter(
        created_at__gte=week_ago,
        is_active=True,
    )

    banners = Banner.objects.filter(is_active=True)

    return render(request, 'blog/catalog.html', {
        'products': products,
        'new_products': new_products,
        'banners': banners,
    })


def home(request):
    q = (request.GET.get('q') or '').strip()

    now = timezone.now()
    week_ago = timezone.now() - timezone.timedelta(days=7)

    new_products = Product.objects.filter(
        is_active=True,
        created_at__gte=week_ago,
    ).select_related('category').order_by('-created_at')[:5]

    top_rated = Product.objects.filter(
        is_active=True,
    ).select_related('category').annotate(
        avg_rating=Avg('reviews__rating'),
        review_count=Count('reviews'),
    ).order_by('-avg_rating', '-review_count', 'name')[:5]

    categories = Category.objects.all().order_by('name')[:10]

    tags = Tag.objects.all().order_by('name').distinct()[:15]

    # Виджет 4 Баннеры (filter + exclude по датам) + select_related для товара
    active_banners = Banner.objects.filter(
        is_active=True,
        starts_at__lte=now,
    ).exclude(
        ends_at__lt=now,
    ).select_related('product').order_by('-starts_at')[:5]

    active_products_total = Product.objects.filter(is_active=True).aggregate(total=Count('id'))['total']

    search_results = []
    if q:
        search_results = Product.objects.filter(
            is_active=True,
        ).filter(
            models.Q(name__icontains=q) |
            models.Q(name_en__icontains=q) |
            models.Q(description__icontains=q) |
            models.Q(category__name__icontains=q) |
            models.Q(tags__name__icontains=q)
        ).distinct().order_by('-created_at')[:20]

    return render(request, 'blog/home.html', {
        'q': q,
        'new_products': new_products,
        'top_rated': top_rated,
        'categories': categories,
        'tags': tags,
        'active_banners': active_banners,
        'active_products_total': active_products_total,
        'search_results': search_results,
    })


def widget_new_products(request):
    week_ago = timezone.now() - timezone.timedelta(days=7)
    products = Product.objects.filter(is_active=True, created_at__gte=week_ago).order_by('-created_at')
    return render(request, 'blog/widget_list.html', {'title': 'Новинки', 'products': products})


def widget_top_rated(request):
    products = Product.objects.filter(is_active=True).annotate(
        avg_rating=Avg('reviews__rating'),
        review_count=Count('reviews'),
    ).order_by('-avg_rating', '-review_count', 'name')
    return render(request, 'blog/widget_list.html', {'title': 'Топ по рейтингу', 'products': products})


def widget_catalog(request):
    products = Product.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'blog/widget_list.html', {'title': 'Все товары', 'products': products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)

    reviews = product.reviews.all()
    avg_rating = product.reviews.aggregate(avg=Avg('rating'))

    form = ReviewForm()

    return render(request, 'blog/product.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating['avg'],
        'form': form,
    })


def orders(request):
    today = timezone.now().date()
    today_orders = Order.objects.filter(
        created_at__date=today,
    )

    now = timezone.now()
    active_banners = Banner.objects.filter(
        is_active=True,
        starts_at__lte=now,
    ).exclude(
        ends_at__lt=now,
    )

    all_orders = Order.objects.filter(
        user__name__icontains='а',
    ).prefetch_related('items__product').order_by('-created_at')

    return render(request, 'blog/orders.html', {
        'today_orders': today_orders,
        'active_banners': active_banners,
        'all_orders': all_orders,
    })


def statistics(request):
    # агрегирование — средняя цена товаров
    avg_price = Product.objects.aggregate(
        avg=Avg('price'),
    )

    # агрегирование — общая сумма всех заказов
    total_revenue = Order.objects.aggregate(
        total=Sum('total_price'),
    )

    # агрегирование — количество активных товаров
    active_products_count = Product.objects.filter(is_active=True).aggregate(
        total=Count('id'),
    )

    # аннотирование — добавляем к каждому товару количество отзывов и среднюю оценку
    products_with_stats = Product.objects.annotate(
        review_count=Count('reviews'),
        avg_rating=Avg('reviews__rating'),
    ).order_by('-review_count')

    return render(request, 'blog/statistics.html', {
        'avg_price': avg_price['avg'],
        'total_revenue': total_revenue['total'],
        'active_products_count': active_products_count['total'],
        'products_with_stats': products_with_stats,
    })


def add_review(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            # Временный пользователь, если нет авторизации
            user, _ = User.objects.get_or_create(email='guest@example.com', defaults={'name': 'Гость'})
            review.user = user
            review.save()
            messages.success(request, 'Отзыв добавлен!')
        else:
            messages.error(request, 'Ошибка в форме')
    return redirect('product_detail', pk=product_id)


def edit_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Отзыв обновлён!')
            return redirect('product_detail', pk=review.product.pk)
    else:
        form = ReviewForm(instance=review)
    return render(request, 'blog/edit_review.html', {'form': form, 'review': review})

def delete_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id)
    product_pk = review.product.pk
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Отзыв удалён!')
        return redirect('product_detail', pk=product_pk)
    return render(request, 'blog/confirm_delete.html', {'review': review})