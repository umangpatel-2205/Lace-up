from django.db import models

class Category(models.Model):
    categoryname = models.CharField(max_length=200)
    brand = models.CharField(max_length=100, blank=True, null=True)  # ✅ Moved brand here
    img=models.ImageField(upload_to='category')

    def __str__(self):
        return self.categoryname


class Product(models.Model):
    category=models.ForeignKey(Category,on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    img=models.ImageField(upload_to='product')
    discount = models.IntegerField(default=0)
    price = models.IntegerField()
    description = models.TextField()
    quantity=models.IntegerField()

    brand = models.CharField(max_length=100, blank=True, null=True)
    size = models.JSONField(default=list, blank=True, null=True)  # 👈 change here
    size_stock = models.JSONField(default=dict, blank=True, null=True)

    color = models.CharField(max_length=50, blank=True, null=True)
    material = models.CharField(max_length=100, blank=True, null=True)  # leather, canvas, etc.

    def __str__(self):
        return f"{self.name} ({self.brand})"

    def total_stock(self):
        if isinstance(self.size_stock, dict):
            return sum(self.size_stock.values())
        return 0

    def discounted_price(self):
        if self.discount and self.discount < self.price:
            return self.price - self.discount
        return self.price


class UserRegister(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    password = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    phone = models.IntegerField()



class Contactus(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.IntegerField()
    message=models.TextField()

class Feedback(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.IntegerField()
    feedback=models.TextField()



class Ordermodel(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Shipped", "Shipped"),
        ("Out for Delivery", "Out for Delivery"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    ]
    user = models.ForeignKey(UserRegister, on_delete=models.CASCADE, related_name='orders', null=True,blank=True)
    productid=models.CharField(max_length=200)
    productqty=models.CharField(max_length=200)
    selected_size = models.CharField(max_length=50, blank=True, null=True)
    userId = models.CharField(max_length=200)
    userName = models.CharField(max_length=200)
    userEmail = models.EmailField()
    userContact = models.IntegerField()
    address = models.CharField(max_length=200, null=True,blank = True)
    orderAmount = models.IntegerField()
    paymentMethod = models.CharField(max_length=200)
    transactionId = models.CharField(max_length=200)
    orderDate = models.DateTimeField(auto_created=True,auto_now=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    coupon_code = models.CharField(max_length=50, null=True, blank=True)


from django.db import models
from .models import UserRegister, Product  # make sure paths are correct

class Cart(models.Model):
    user = models.ForeignKey(UserRegister, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return sum(item.subtotal() for item in self.cartitem_set.all())

    def __str__(self):
        return f"Cart of {self.user.email}"


class CartItem(models.Model):
    user = models.ForeignKey(UserRegister, on_delete=models.CASCADE, null =True, blank = True)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.product.discounted_price() * self.quantity

    def __str__(self):
        return f"{self.product.name} (x{self.quantity})"



class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100, blank=True, null=True)  # new field for display name
    discount_type = models.CharField(
        max_length=10,
        choices=[("percent", "Percentage"), ("amount", "Fixed Amount")],
        default="percent",
    )
    discount_value = models.FloatField()
    min_amount = models.FloatField(default=0)  # Minimum order value
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.code

# models.py
class UserAddress(models.Model):
    LABEL_CHOICES = [
        ('Home', 'Home'),
        ('Office', 'Office'),
        ('Other', 'Other'),
    ]
    user = models.ForeignKey(UserRegister, on_delete=models.CASCADE)
    label = models.CharField(max_length=20, choices=LABEL_CHOICES, default='Home')
    street = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.label} - {self.street}, {self.city}, {self.state}"
