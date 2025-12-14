from django.contrib import admin

# Register your models here.
from ecommerceapp.models import Contact, Product

admin.site.register(Contact)
admin.site.register(Product)
