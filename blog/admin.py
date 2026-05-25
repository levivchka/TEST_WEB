from django.contrib import admin
from .models import (
    Role, OrderStatus, Category, Tag,
    User, Product, Order, OrderItem, Review, Banner,
    Favorite, PriceList
)
from django.http import HttpResponse


def generate_pdf(modeladmin, request, queryset):
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
    except ModuleNotFoundError as exc:
        return HttpResponse(
            'Не установлена зависимость reportlab. Выполни: pip install -r requirements.txt',
            status=500,
            content_type='text/plain; charset=utf-8',
        )

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="products.pdf"'
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    p.drawString(30, height - 30, "Spisok tovarov")  # латиница
    y = height - 60
    for product in queryset:
        p.drawString(30, y, f"ID: {product.id} — {product.price} rub.")
        y -= 20
        if y < 50:
            p.showPage()
            y = height - 30
    p.save()
    return response


generate_pdf.short_description = "Создать PDF с выбранными товарами"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('id', 'name')
    search_fields = ('name',)


@admin.register(OrderStatus)
class OrderStatusAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('id', 'name')
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'parent')
    list_display_links = ('id', 'name')
    list_filter = ('parent',)
    search_fields = ('name',)
    raw_id_fields = ('parent',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('id', 'name')
    search_fields = ('name',)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'get_role', 'created_at')
    list_display_links = ('id', 'name')
    list_filter = ('role',)
    search_fields = ('name', 'email')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('role',)

    @admin.display(description='Роль')
    def get_role(self, obj):
        return obj.role.name if obj.role else '—'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    raw_id_fields = ('product',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_user', 'status', 'total_price', 'created_at')
    list_display_links = ('id', 'get_user')
    list_filter = ('status',)
    search_fields = ('user__name', 'user__email', 'delivery_address')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('user', 'status')
    inlines = [OrderItemInline]

    @admin.display(description='Покупатель')
    def get_user(self, obj):
        return str(obj.user)


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'name_en',
        'category',
        'price',
        'stock_quantity',
        'is_active',
        'get_discount',
    )
    list_display_links = ('id', 'name')
    list_filter = ('is_active', 'category')
    search_fields = ('name', 'description', 'category__name', 'tags__name')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('category',)
    filter_horizontal = ('tags',)
    inlines = [ReviewInline]
    actions = [generate_pdf]  # добавили действие

    @admin.display(description='Скидка')
    def get_discount(self, obj):
        if obj.old_price and obj.old_price > obj.price:
            pct = round((1 - obj.price / obj.old_price) * 100)
            return f'-{pct}%'
        return '—'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_product', 'get_user', 'rating', 'created_at')
    list_display_links = ('id',)
    list_filter = ('rating',)
    search_fields = ('product__name', 'user__name', 'user__email', 'text')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('product', 'user')

    @admin.display(description='Товар')
    def get_product(self, obj):
        return obj.product.name

    @admin.display(description='Пользователь')
    def get_user(self, obj):
        return str(obj.user)


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'get_product',
        'is_active',
        'starts_at',
        'ends_at',
        'get_status',
    )
    list_display_links = ('id', 'title')
    list_filter = ('is_active',)
    search_fields = ('title', 'product__name')
    raw_id_fields = ('product',)
    readonly_fields = ('get_status',)
    date_hierarchy = 'starts_at'

    @admin.display(description='Товар')
    def get_product(self, obj):
        return obj.product.name if obj.product else '—'

    @admin.display(description='Сейчас активен')
    def get_status(self, obj):
        return 'Да' if obj.is_currently_active() else 'Нет'


@admin.register(PriceList)
class PriceListAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at')
    search_fields = ('title',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'added_at')
    list_display_links = ('id',)
    list_filter = ('added_at',)
    search_fields = ('user__email', 'user__name', 'product__name')
    date_hierarchy = 'added_at'
    raw_id_fields = ('user', 'product')
