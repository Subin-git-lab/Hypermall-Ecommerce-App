from django.db import models
from django.contrib.auth.models import User
from shop.views import Products


class Cart(models.Model):
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)
    date_added = models.DateTimeField(auto_now_add=True)

    def subtotal(self):
        return self.quantity * self.product.price


    def __str__(self):
        return str(self.user.username)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order_amount=models.IntegerField(null=True)
    order_id=models.CharField(max_length=50,null=True)
    ordered_date=models.DateTimeField(auto_now_add=True)
    payment_method=models.CharField(max_length=50,null=True)
    address=models.TextField(null=True)
    phone=models.IntegerField(null=True)
    is_ordered=models.BooleanField(default=False)
    delivery_status=models.CharField(default="Pending",max_length=50,null=True)

# o=Order.objects.filter(user=request.user,is_ordered=True)
# for i in o:
#     i.order_id
#     i.order_amount
#     i.ordered_date
#     for j in i.items.all:
#         j.product.name
#         j.product.img
#         j.quantity


    def __str__(self):
        return str(self.order_id)

class OrderItems(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)

    def __str__(self):
        return str(self.order.order_id)


