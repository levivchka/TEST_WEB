# admin.py
from django.contrib import admin
from .models import (
    Role, OrderStatus, Category, Tag,
    User, Product, Order, OrderItem, Review, Banner
)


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
    list_display = ('id', 'name', 'category', 'price', 'stock_quantity', 'is_active', 'get_discount')
    list_display_links = ('id', 'name')
    list_filter = ('is_active', 'category')
    search_fields = ('name', 'description', 'category__name', 'tags__name')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('category',)
    filter_horizontal = ('tags',)
    inlines = [ReviewInline]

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
    list_display = ('id', 'title', 'get_product', 'is_active')
    list_display_links = ('id', 'title')
    list_filter = ('is_active',)
    search_fields = ('title', 'product__name')
    raw_id_fields = ('product',)

    @admin.display(description='Товар')
    def get_product(self, obj):
        return obj.product.name if obj.product else '—'