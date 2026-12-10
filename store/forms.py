from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Product, Store, Review

class UserRegisterForm(UserCreationForm):
    account_type = forms.ChoiceField(choices=[('Vendor', 'Vendor'), ('Buyer', 'Buyer')])
    
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('email',)

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['store', 'name', 'description', 'price', 'stock'] # Added 'store'

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(ProductForm, self).__init__(*args, **kwargs)
        if user:
            # Only show stores owned by the logged-in vendor
            self.fields['store'].queryset = Store.objects.filter(owner=user)

class StoreForm(forms.ModelForm):
    class Meta:
        model = Store
        fields = ['name', 'description']

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']