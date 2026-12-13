from django.db import models

# Create your models here.
class Category(models.Model):
    name=models.CharField(max_length=50,unique=True)
    description=models.TextField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
class Product(models.Model):
    name=models.CharField(max_length=50)
    category=models.ForeignKey(Category,on_delete=models.PROTECT,related_name='products')
    price=models.DecimalField(max_digits=10,decimal_places=2)
    quantity=models.PositiveIntegerField(default=0)
    min_stock=models.PositiveIntegerField(default=5)
    description=models.TextField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
class StockTransaction(models.Model):
    TRANSACTION_TYPE = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
    ]
    product=models.ForeignKey(Product,on_delete=models.PROTECT,related_name='transactions')
    transaction_type=models.CharField(max_length=3,choices=TRANSACTION_TYPE)
    quantity=models.PositiveIntegerField()
    note=models.TextField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
         return f"{self.product.name}-{self.transaction_type}"
