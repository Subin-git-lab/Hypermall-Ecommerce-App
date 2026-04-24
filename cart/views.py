from django.shortcuts import render,redirect
from django.utils.decorators import method_decorator
from django.views import View
import razorpay
import uuid
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from shop.views import Products

from cart.models import Cart, Order, OrderItems
from cart.forms import OrderForm

class CartView(View):
    def get(self, request):
        items = Cart.objects.filter(user=request.user)
        return render(request, 'cart.html', {'items': items})

class AddToCart(View):
    def get(self,request,i):
        u=request.user #logged in user
        p=Products.objects.get(id=i) #product selected by user

        try:
            c=Cart.objects.get(user=u,product=p) #checks whether the specified
            #product already in cart
            c.quantity+=1 #if yes, quantity will increase by 1
            c.save()
        except: #else creates a new cart record with quantity 1
            c=Cart.objects.create(user=u,product=p,quantity=1)
            c.save()
        return redirect('cartview')

class CartView(View):
    def get(self, request):
        c=Cart.objects.filter(user=request.user)
        total=0
        for i in c:
            total=total+(i.quantity*i.product.price)
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)

class CartDecrement(View):
    def get(self,request,i):
        try:
            c=Cart.objects.get(id=i)
            if c.quantity>1:
                c.quantity-=1
                c.save()
            else:
                c.delete()
        except:
            pass
        return redirect('cartview')

class CartRemove(View):
    def get(self,request,i):
        try:
            c=Cart.objects.get(id=i)
            c.delete()
        except:
            pass
        return redirect('cartview')

class Checkout(View):
    def post(self,request):
        form=OrderForm(request.POST)
        if form.is_valid():
            print("hello")
            u=form.save(commit=False)
            #user
            user=request.user
            u.user=user

            #totalamount
            c=Cart.objects.filter(user=user)
            total=0
            for i in c:
                total=total+(i.quantity*i.product.price)
            print(total)
            u.order_amount=total
            u.save()
            if(u.payment_method=="ONLINE"):
                # create a razorpay client connection using API keys
                client=razorpay.Client(auth=("rzp_test_SeUjwgIYWaSrxT","NKcV9TmjMb1Cxv0vVGaBeTKM"))

                # creates a new order in razorpay
                response_payment=client.order.create({'amount':int(u.order_amount*100),'currency':'INR'})

                #retrieve the order id from response payment
                id=response_payment['id']

                #adds to the order record stored in our db table
                u.order_id=id
                u.save()
                # ✅ SAVE CART ITEMS BEFORE PAYMENT (FIX)
                cart_items = Cart.objects.filter(user=user)
                order=Order.objects.create(user=request.user)

                for item in cart_items:
                    OrderItems.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity
                    )
                context={'payment':response_payment}

            else:#COD
                id=uuid.uuid4().hex[:14]
                i='order_COD'+ id
                u.order_id=i
                u.is_ordered=True
                u.save()

                #cart
                c= Cart.objects.filter(user=user)
                for i in c:
                    item=OrderItems.objects.create(order=u,product=i.product,quantity=i.quantity)
                    item.save()
                c.delete()
            return render(request,'payment.html',context)

    def get(self,request):
        form=OrderForm()
        context={'form':form}
        return render(request,'checkout.html',context)

@method_decorator(csrf_exempt,name='dispatch')
class PaymentSuccess(View):
    def post(self,request):
        print("PaymentSuccess HIT")
        response=request.POST
        print(response)

#after successful payment mark the order record as True
        id=request.POST.get('razorpay_order_id')
        o=Order.objects.get(order_id=id)
        o.is_ordered=True
        o.save()

        cart_items = Cart.objects.filter(user=o.user)

        print("Cart count:", cart_items.count())  # debug

        for item in cart_items:
            OrderItems.objects.create(
                order=o,
                product=item.product,
                quantity=item.quantity
            )

        # clear cart AFTER saving
        cart_items.delete()

        return render(request,'paymentsuccess.html')

class OrderSummary(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request,'ordersummary.html',context)
