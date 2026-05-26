from django import forms

from .models import Review, Product, Category


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(choices=Review.RatingChoices.choices),
            'text': forms.Textarea(attrs={'rows': 4, 'class': 'neko-input'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'name_en',
            'description',
            'price',
            'old_price',
            'stock_quantity',
            'category',
            'is_active',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'neko-input'}),
            'name_en': forms.TextInput(attrs={'class': 'neko-input'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'neko-input'}),
            'price': forms.NumberInput(attrs={'class': 'neko-input', 'step': '0.01'}),
            'old_price': forms.NumberInput(attrs={'class': 'neko-input', 'step': '0.01'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'neko-input'}),
            'category': forms.Select(attrs={'class': 'neko-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'neko-checkbox'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'is_active':
                field.required = name in ('name', 'price')
