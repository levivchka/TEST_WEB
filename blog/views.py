from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db.models import Avg, Count, Sum
from django.contrib import messages

from .models import Product, Order, Banner, Review, User
from .forms import ReviewForm


def catalog(request):
    # filter() + exclude() + order_by() + __ метод + __ связная таблица
    products = Product.product_manager.active().select_related('category').filter(
        stock_quantity__gt=0,
    ).exclude(
        category__name='Аксессуары',
    ).order_by('price')

    # timezone пример 1 — новинки за 7 дней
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


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # related_name — обращаемся к отзывам через related_name='reviews'
    reviews = product.reviews.all()
    avg_rating = product.reviews.aggregate(avg=Avg('rating'))

    # Форма для отзыва
    form = ReviewForm()

    return render(request, 'blog/product.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating['avg'],
        'form': form,
    })


def orders(request):
    # timezone пример 2 — заказы за сегодня
    today = timezone.now().date()
    today_orders = Order.objects.filter(
        created_at__date=today,
    )

    # timezone пример 3 — активные баннеры по дате
    now = timezone.now()
    active_banners = Banner.objects.filter(
        is_active=True,
        starts_at__lte=now,
    ).exclude(
        ends_at__lt=now,
    )

    # __ два уровня вложенности + prefetch_related для оптимизации
    all_orders = Order.objects.filter(
        user__name__icontains='а',
    ).prefetch_related('items__product').order_by('-created_at')

    return render(request, 'blog/orders.html', {
        'today_orders': today_orders,
        'active_banners': active_banners,
        'all_orders': all_orders,
    })


def statistics(request):
    # агрегирование 1 — средняя цена товаров
    avg_price = Product.objects.aggregate(
        avg=Avg('price'),
    )

    # агрегирование 2 — общая сумма всех заказов
    total_revenue = Order.objects.aggregate(
        total=Sum('total_price'),
    )

    # аннотирование — добавляем к каждому товару количество отзывов и среднюю оценку
    products_with_stats = Product.objects.annotate(
        review_count=Count('reviews'),
        avg_rating=Avg('reviews__rating'),
    ).order_by('-review_count')

    return render(request, 'blog/statistics.html', {
        'avg_price': avg_price['avg'],
        'total_revenue': total_revenue['total'],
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