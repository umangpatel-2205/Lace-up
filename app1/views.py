import os
from django.shortcuts import render,redirect
from django.http import HttpResponse
from app1.models import *
# Create your views here.


def login(request):
    if request.method == "POST":
        email1 = request.POST['email']
        password1 = request.POST['password']
        try:
            data = UserRegister.objects.get(email=email1, password=password1)
            request.session['email'] = data.email

            return redirect('index')
        except UserRegister.DoesNotExist:
            return render(request, 'login.html', {'message': 'Invalid email or password'})
    return render(request, 'login.html')


def logout(request):
    request.session.flush()  # ✅ clears session
    return redirect('index')

def index(request):
    if 'email' in request.session:
        a=request.session['email']
        data=Category.objects.all()
        return render(request,'base.html',{'data':data,'a':a})
    else:
        data=Category.objects.all()
        return render(request,'base.html',{'data':data})

from django.shortcuts import render
from .models import Product

from django.shortcuts import render
from .models import Product, Category, CartItem, Cart, UserRegister

from django.shortcuts import render
from .models import Product, Category, CartItem, Cart

from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category, Cart, CartItem, UserRegister

def get_logged_in_user(request):
    email = request.session.get("email")
    if not email:
        return None
    return UserRegister.objects.get(email=email)
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Product, Category, Cart, CartItem, UserRegister

def get_logged_in_user(request):
    email = request.session.get("email")
    if not email:
        return None
    return UserRegister.objects.get(email=email)

def productall(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    # Filters
    category_id = request.GET.get('category')
    brand = request.GET.get('brand')
    color = request.GET.get('color')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if category_id and category_id.isdigit():
        products = products.filter(category_id=category_id)
    if brand:
        products = products.filter(brand__icontains=brand)
    if color:
        products = products.filter(color__icontains=color)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Prepare product data
    product_list = []
    for p in products:
        product_list.append({
            'id': p.id,
            'name': p.name,
            'img': p.img,
            'category': p.category.categoryname,
            'brand': p.brand,
            'price': p.price,
            'discount': p.discount,
            'discounted_price': p.discounted_price(),
            'description': p.description,
        })

    # Get cart info
    cart_dict = {}
    user = get_logged_in_user(request)
    if user:
        cart, created = Cart.objects.get_or_create(user=user)
        cart_items = CartItem.objects.filter(cart=cart)
        for item in cart_items:
            cart_dict[item.product.id] = {
                'item_id': item.id,
                'quantity': item.quantity
            }

    context = {
        'data': product_list,
        'categories': categories,
        'cart_dict': cart_dict,
    }

    return render(request, 'productall.html', context)


def add_to_cart_ajax(request):
    if request.method == "POST":
        product_id = int(request.POST.get("product_id"))
        qty = int(request.POST.get("quantity", 1))
        user = get_logged_in_user(request)
        if not user:
            return JsonResponse({"status": "error", "msg": "Login required"})

        product = get_object_or_404(Product, id=product_id)
        cart, created = Cart.objects.get_or_create(user=user)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if not created:
            cart_item.quantity += qty
        else:
            cart_item.quantity = qty
        cart_item.save()

        return JsonResponse({"status": "success", "quantity": cart_item.quantity, "item_id": cart_item.id})
    return JsonResponse({"status": "error", "msg": "Invalid request"})


def update_cart_ajax(request):
    if request.method == "POST":
        item_id = int(request.POST.get("item_id"))
        quantity = int(request.POST.get("quantity"))
        user = get_logged_in_user(request)
        if not user:
            return JsonResponse({"status": "error", "msg": "Login required"})

        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=user)
        if quantity <= 0:
            cart_item.delete()
            return JsonResponse({"status": "removed", "item_id": item_id})
        else:
            cart_item.quantity = quantity
            cart_item.save()
            return JsonResponse({"status": "updated", "quantity": cart_item.quantity, "item_id": item_id})
    return JsonResponse({"status": "error", "msg": "Invalid request"})

def add_to_cart(request, product_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login1")  # Adjust to your login url

    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    qty = int(request.POST.get("quantity", 1))
    if not created:
        cart_item.quantity += qty
    else:
        cart_item.quantity = qty
    cart_item.save()

    return redirect("productall")


def update_cart(request, item_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("login1")

    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=user)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()

    return redirect("productall")







def productcategorywise(request,id):
    if 'email' in request.session:
        a=request.session['email']
        data=Product.objects.filter(category=id)
        return render(request,'productall.html',{'data':data,'a':a})
    else:
        data=Product.objects.filter(category=id)
        return render(request,'productall.html',{'data':data})

def singleproduct(request,id):
    if 'email' in request.session:
        a=request.session['email']
        data=Product.objects.get(pk=id)
        return render(request,'singleproduct.html',{'data':data,'a':a})
    else:
        data=Product.objects.get(pk=id)
        return render(request,'singleproduct.html',{'data':data})

def register(request):
    if request.method=="POST":
        name1=request.POST['name']
        email1=request.POST['email']
        password1=request.POST['password']
        phone1=request.POST['phone']
        address1=request.POST['address']
        print(name1,email1,password1,address1,phone1)
        data=UserRegister(name=name1,email=email1,password=password1,phone=phone1,address=address1)
        a=UserRegister.objects.filter(email=email1)
        if len(a)==0:
            data.save()
            return redirect('login1')
        else:
            return render(request,'register.html',{'message':"user alredy exist"})

    return render(request,'register.html')
def profile(request):
    if 'email' in request.session:
        a = request.session['email']
        user_profile = UserRegister.objects.get(email=a)
        user_orders = Ordermodel.objects.filter(userEmail=a).order_by('-orderDate')  # newest first

        prolist = []

        for order in user_orders:
            # Split productid string into list of IDs
            product_ids = order.productid.split(',')
            qty_list = order.productqty.split(',') if order.productqty else []

            for idx, pid in enumerate(product_ids):
                try:
                    productdata = Product.objects.get(id=int(pid.strip()))
                    prolist.append({
                        'img': productdata.img,
                        'id': productdata.id,
                        'name': productdata.name,
                        'orderDate': order.orderDate,
                        'productqty': qty_list[idx] if idx < len(qty_list) else 1,  # match quantity if available
                        'transactionId': order.transactionId,
                        'paymentMethod': order.paymentMethod,
                        'orderAmount': order.orderAmount
                    })
                except Product.DoesNotExist:
                    # Skip if product not found
                    continue

        context = {
            'profile': user_profile,
            'orders': prolist,
            'a': a
        }

        if request.method == 'POST' and 'logout' in request.POST:
            logout(request)
            return redirect('login1')
        else:
            return render(request, 'profile.html', context)

    else:
        return redirect('login1')


def myorder(request):
    if 'email' in request.session:
        a = request.session['email']
        user_orders = Ordermodel.objects.filter(userEmail=a).order_by('-orderDate')  # 👈 newest first

        return render(request, 'myorder.html', {
            'a': a,
            'orders': user_orders
        })
    else:
        return redirect('login1')


def order_detail(request, order_id):
    try:
        order = Ordermodel.objects.get(id=order_id)
        product_ids = [pid.strip() for pid in order.productid.split(',') if pid.strip().isdigit()]
        qtys = [q.strip() for q in order.productqty.split(',') if q.strip()]

        products = Product.objects.filter(id__in=product_ids)
        products_with_qty = list(zip(products, qtys))  # 👈 pair products with quantities

    except Ordermodel.DoesNotExist:
        return redirect('myorder')

    return render(request, 'order_detail.html', {
        'order': order,
        'products_with_qty': products_with_qty,
    })







def changepass(request):
    if 'email' in request.session:
        a=request.session['email']
        user=UserRegister.objects.get(email=a)
        if request.method=="POST":
            old=request.POST['oldpass']
            newpass=request.POST['newpass']
            newpass1=request.POST['newpass1']
            if old==user.password:
                if newpass==newpass1:
                    user.password=newpass
                    user.save()
                    return render(request,'changepass.html',{'message':"New password update",'a':a})
                else:
                    return render(request,'changepass.html',{'message':"New password not match",'a':a})
            else:
                return render(request,'changepass.html',{'message':"Old password not match",'a':a})

        return render(request,'changepass.html',{'a':a})
    else:
        return redirect('login1')


def contact(request):
    if 'email' in request.session:
        a=request.session['email']
        data=UserRegister.objects.get(email=a)
        if request.method=="POST":
            contact_us=Contactus()
            contact_us.name=request.POST['name']
            contact_us.email=request.POST['email']
            contact_us.phone=request.POST['phone']
            contact_us.message=request.POST['message']
            contact_us.save()
            return render(request,'contactus.html',{'message':"Message Sent Successfully",'a':a})
        return render(request,'contactus.html',{'data':data,'a':a})
    else:
        if request.method=="POST":
            contact_us=Contactus()
            contact_us.name=request.POST['name']
            contact_us.email=request.POST['email']
            contact_us.phone=request.POST['phone']
            contact_us.message=request.POST['message']
            contact_us.save()
            return render(request,'contactus.html',{'message':"Message Sent Successfully"})
        return render(request,'contactus.html')

def feedback(request):
    if 'email' in request.session:
        a=request.session['email']
        data=UserRegister.objects.get(email=a)
        if request.method=="POST":
            fb=Feedback()
            fb.name=request.POST['name']
            fb.email=request.POST['email']
            fb.phone=request.POST['phone']
            fb.feedback=request.POST['feedback']
            fb.save()
            return render(request,'feedback.html',{'message':"Feedback submitted Successfully",'a':a})
        return render(request,'feedback.html',{'data':data,'a':a})
    else:
        if request.method=="POST":
            fb=Feedback()
            fb.name=request.POST['name']
            fb.email=request.POST['email']
            fb.phone=request.POST['phone']
            fb.feedback=request.POST['feedback']
            fb.save()
            return render(request,'feedback.html',{'message':"Feedback submitted Successfully"})
        return render(request,'feedback.html')


import razorpay
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponse
import razorpay
from .models import Product, UserRegister

RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))


from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import razorpay

from .models import Product, UserRegister, Ordermodel, Category

# ✅ Razorpay client setup
RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))


# ✅ Buy Now View
def buynow(request):
    if 'email' not in request.session:
        messages.error(request, "Please log in to continue.")
        return redirect('login')

    user = UserRegister.objects.get(email=request.session['email'])

    if request.method == "GET":
        product_id = request.GET.get('id')
        quantity = int(request.GET.get('quantity', 1))
        selected_size = request.GET.get('selected_size')

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            messages.error(request, "Product not found.")
            return redirect('index')

        discounted_price = product.discounted_price() if hasattr(product, 'discounted_price') else product.price
        total = discounted_price * quantity

        return render(request, "checkoutsingle.html", {
            "user": user,
            "product": product,
            "quantity": quantity,
            "selected_size": selected_size,
            "total": total
        })

    elif request.method == "POST":
        product_id = request.POST.get('productid')
        quantity = int(request.POST.get('quantity'))
        selected_size = request.POST.get('selected_size')
        address_option = request.POST.get('address_option')
        payment_method = request.POST.get('payment_method')
        final_total = float(request.POST.get('final_total', 0))  # ✅ Offer-applied total

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            messages.error(request, "Product not found.")
            return redirect('index')

        # Determine address
        if address_option == "alternate":
            address = request.POST.get('alternate_address')
        else:
            address = user.address

        # Save session data
        request.session['productid'] = product.id
        request.session['quantity'] = quantity
        request.session['selected_size'] = selected_size
        request.session['orderAmount'] = final_total  # ✅ Offer total saved
        request.session['userid'] = user.id
        request.session['username'] = user.name
        request.session['userEmail'] = user.email
        request.session['userContact'] = user.phone
        request.session['address'] = address
        request.session['paymentMethod'] = payment_method

        # Payment
        if payment_method == "Online":
            order = client.order.create({
                'amount': int(final_total * 100),  # ✅ Offer total for Razorpay
                'currency': 'INR',
                'payment_capture': '1'
            })
            request.session['razorpay_order_id'] = order['id']
            return redirect('razorpayView')
        else:
            # ✅ COD save in DB with discounted total
            Ordermodel.objects.create(
                user=user,
                productid=product.id,
                productqty=quantity,
                selected_size=selected_size,
                userId=user.id,
                userName=user.name,
                userEmail=user.email,
                userContact=user.phone,
                address=address,
                orderAmount=final_total,  # ✅ Use discounted total
                paymentMethod="Cash on Delivery",
                transactionId="COD"
            )
            return render(request, "cashondelivery.html")

    return redirect('index')



from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest
from django.core.mail import send_mail
from django.conf import settings
import razorpay
from .models import Product, UserRegister, Ordermodel

# Razorpay credentials
RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))


from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.conf import settings
import razorpay
from .models import UserRegister, Product, Coupon, Ordermodel, UserAddress

RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))

def checkout_single(request):
    if "email" not in request.session:
        return redirect("login1")

    user = UserRegister.objects.get(email=request.session['email'])
    saved_addresses = UserAddress.objects.filter(user=user)

    # ----------- GET -----------
    if request.method == "GET":
        product_id = request.GET.get("id")
        quantity = int(request.GET.get("quantity", 1))
        selected_size = request.GET.get("selected_size")

        product = Product.objects.get(id=product_id)
        total = product.discounted_price() * quantity
        coupons = Coupon.objects.filter(active=True)

        return render(request, "checkoutsingle.html", {
            "user": user,
            "product": product,
            "quantity": quantity,
            "selected_size": selected_size,
            "total": total,
            "coupons": coupons,
            "addresses": saved_addresses,
        })

    # ----------- POST -----------
    product_id = request.POST.get("productid")
    quantity = int(request.POST.get("quantity"))
    selected_size = request.POST.get("selected_size")
    payment_method = request.POST.get("payment_method")
    final_total = float(request.POST.get("final_total"))
    coupon_code = request.POST.get("coupon_code")

    # ADDRESS
    address_option = request.POST.get("address_option")
    saved_addr_id = request.POST.get("saved_address_id")

    if address_option == "saved" and saved_addr_id:
        addr = UserAddress.objects.get(id=saved_addr_id)
        address = f"{addr.street}, {addr.city}, {addr.state}, {addr.country}-{addr.pincode}"

    elif address_option == "alternate":
        addr = UserAddress.objects.create(
            user=user,
            label=request.POST.get("new_label"),
            street=request.POST.get("street"),
            city=request.POST.get("city"),
            state=request.POST.get("state"),
            country=request.POST.get("country"),
            pincode=request.POST.get("pincode")
        )
        address = f"{addr.street}, {addr.city}, {addr.state}, {addr.country}-{addr.pincode}"

    else:
        address = user.address

    product = Product.objects.get(id=product_id)

    # ---------------- ONLINE PAYMENT ----------------
    # ---------------- ONLINE PAYMENT ----------------
    if payment_method == "Online":
        amount_paisa = int(float(final_total) * 100)

        order = client.order.create({
            "amount": amount_paisa,
            "currency": "INR",
            "payment_capture": "1"
        })

        request.session.update({
            "productid": product_id,
            "quantity": quantity,
            "selected_size": selected_size,
            "orderAmount": final_total,
            "userid": user.id,
            "username": user.name,
            "userEmail": user.email,
            "userContact": user.phone,
            "address": address,
            "coupon_code": coupon_code,

            # IMPORTANT FIX
            "paymentMethod": "Online",

            # IMPORTANT FIX
            "razorpay_order_id": order["id"],
        })

        return redirect("razorpayView")

    # ---------------- COD ----------------
    Ordermodel.objects.create(
        user=user,
        productid=product.id,
        productqty=quantity,
        selected_size=selected_size,
        userId=user.id,
        userName=user.name,
        userEmail=user.email,
        userContact=user.phone,
        address=address,
        orderAmount=final_total,
        paymentMethod="Cash on Delivery",
        transactionId="COD",
        coupon_code=coupon_code
    )

    return render(request, "cashondelivery.html")



# ✅ Razorpay Checkout View
def razorpayView(request):
    if 'orderAmount' not in request.session:
        return redirect('index')

    razorpay_order_id = request.session['razorpay_order_id']
    order_amount = float(request.session['orderAmount'])
    amount_paisa = int(order_amount * 100)

    context = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_merchant_key': RAZOR_KEY_ID,
        'razorpay_amount': amount_paisa,
        'currency': 'INR',
        'callback_url': '/paymenthandler/',
    }
    return render(request, 'razorpayDemo.html', context)

# ✅ Payment Handler (Razorpay Webhook)
@csrf_exempt
def paymenthandler(request):
    if request.method == "POST":
        try:
            payment_id = request.POST.get('razorpay_payment_id', '')
            razorpay_order_id = request.POST.get('razorpay_order_id', '')
            signature = request.POST.get('razorpay_signature', '')

            params_dict = {
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }

            # ✅ Verify payment signature
            client.utility.verify_payment_signature(params_dict)

            # ✅ Save Order in DB
            order = Ordermodel()
            order.productid = request.session['productid']
            order.productqty = request.session['quantity']
            order.selected_size = request.session['selected_size']
            order.userId = request.session['userid']
            order.userName = request.session['username']
            order.userEmail = request.session['userEmail']
            order.userContact = request.session['userContact']
            order.address = request.session['address']
            order.orderAmount = request.session['orderAmount']
            order.paymentMethod = request.session['paymentMethod']
            order.transactionId = payment_id
            order.user = UserRegister.objects.get(id=request.session['userid'])
            order.save()

            # ✅ Update stock
            product = Product.objects.get(id=request.session['productid'])
            size = request.session['selected_size']
            qty = int(request.session['quantity'])
            if size in product.size_stock:
                product.size_stock[size] -= qty
                product.save()

            # ✅ Send Confirmation Email
            subject = f"Order Confirmation - {product.name}"
            message = f"""
Hello {order.userName},

Thank you for your purchase! 🎉

Here are your order details:

Product: {product.name}
Quantity: {order.productqty}
Size: {order.selected_size}
Price: ₹{order.orderAmount}
Status: Paid ✅
Transaction ID: {order.transactionId}

Your order will be processed soon.  
Thank you for shopping with us!  

- LaceUp Team
"""
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [order.userEmail],
                fail_silently=False,
            )

            # ✅ Clear session order data
            keys_to_delete = [
                'productid','quantity','selected_size','userid','username',
                'userEmail','userContact','address','orderAmount',
                'paymentMethod','razorpay_order_id'
            ]
            for k in keys_to_delete:
                if k in request.session:
                    del request.session[k]

            return redirect('orderSuccessView')

        except Exception as e:
            print("Payment error:", e)
            return HttpResponseBadRequest("Payment Failed")
    else:
        return HttpResponseBadRequest("Invalid request method")





RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))







def successview(request):
    if 'email' in request.session:
        a = request.session['email']
        # Get the latest order for this user
        order = Ordermodel.objects.filter(userEmail=a).order_by('-orderDate').first()
        # Get product(s) info
        product = Product.objects.get(id=order.productid)
        return render(request, 'cashondelivery.html', {'a': a, 'order': order, 'products':[product]})
    else:
        return HttpResponseBadRequest()

from django.shortcuts import render

def cod_success_view(request):
    # Save order in DB like razorpayView, but paymentMethod = "Cash"
    # Clear session after saving
    return render(request, "cashondelivery.html")


def about(request):
    return render(request, 'about.html')



from django.shortcuts import render, get_object_or_404
from .models import Product, Category

from django.shortcuts import render, get_object_or_404
from .models import Category, Product

def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)

    # Get filter params
    brand = request.GET.get('brand')
    color = request.GET.get('color')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if brand:
        products = products.filter(brand__iexact=brand)
    if color:
        products = products.filter(color__iexact=color)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Unique options for dropdowns
    brands = Product.objects.filter(category=category).values_list('brand', flat=True).distinct()
    colors = Product.objects.filter(category=category).values_list('color', flat=True).distinct()

    return render(request, 'category.html', {
        'category': category,
        'products': products,
        'brands': brands,
        'colors': colors,
    })

from django.shortcuts import render
from .models import Product

def all_products(request):
    products = Product.objects.all()

    # Get filter params
    brand = request.GET.get('brand')
    color = request.GET.get('color')
    size = request.GET.get('size')
    material = request.GET.get('material')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if brand:
        products = products.filter(brand__iexact=brand)
    if color:
        products = products.filter(color__iexact=color)
    if size:
        products = products.filter(size__iexact=size)
    if material:
        products = products.filter(material__iexact=material)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Distinct filter options
    brands = Product.objects.values_list('brand', flat=True).distinct()
    colors = Product.objects.values_list('color', flat=True).distinct()
    sizes = Product.objects.values_list('size', flat=True).distinct()
    materials = Product.objects.values_list('material', flat=True).distinct()

    return render(request, 'productall.html', {
        'data': products,
        'brands': brands,
        'colors': colors,
        'sizes': sizes,
        'materials': materials,
    })






from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login

from django.contrib.auth.models import User

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Check if user exists and is staff/superuser
        user = authenticate(username=username, password=password)

        user = authenticate(username=username, password=password)

        if user is not None and user.is_staff:
            auth_login(request, user)  # ✅ Now calling Django's login function
            return redirect("admin_dashboard")
        else:
            messages.error(request, "Invalid admin credentials")
            return redirect("admin_login")

    return render(request, "adminlogin.html")


from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test

def is_admin(user):
    return user.is_staff  # Only staff users can access

from django.shortcuts import render
from .models import Category, Product, UserRegister, Ordermodel
from django.db.models import Count

from django.shortcuts import render
from .models import Category, Product, UserRegister, Ordermodel, Feedback

from django.shortcuts import render
from django.db.models import Q
from .models import Category, Product, UserRegister, Ordermodel

from django.shortcuts import render
from .models import Category, Product, Ordermodel, UserRegister

from django.shortcuts import render
from .models import Category, Product, Ordermodel, UserRegister

def admin_dashboard(request):
    query = request.GET.get("q", "")

    products = Product.objects.all()
    categories = Category.objects.all()
    users = UserRegister.objects.all()
    user_count = users.count()
    orders = Ordermodel.objects.all()
    contacts = Contactus.objects.all()
    feedbacks = Feedback.objects.all()

    # Category Chart Data
    category_labels = [cat.categoryname for cat in categories]
    category_counts = [cat.product_set.count() for cat in categories]

    # User Chart Data
    user_labels = ["Registered Users"]
    user_counts = [user_count]

    # Additional Data for dashboard cards
    total_orders = orders.count()
    delivered_orders = orders.filter(status="Delivered").count()
    pending_orders = orders.filter(status="Pending").count()

    # Top Products by stock (example)
    top_products = products.order_by('-quantity')[:5]

    # Recent Users
    recent_users = users.order_by('-id')[:5]

    context = {
        "products": products,
        "categories": categories,
        "user_count": user_count,
        "orders": orders,
        "contacts": contacts,
        "feedbacks": feedbacks,
        "query": query,
        "category_labels": category_labels,
        "category_counts": category_counts,
        "user_labels": user_labels,
        "user_counts": user_counts,
        "total_orders": total_orders,
        "delivered_orders": delivered_orders,
        "pending_orders": pending_orders,
        "top_products": top_products,
        "recent_users": recent_users,
    }
    return render(request, "admindashboard.html", context)




from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category, UserRegister

from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category
from app1.forms import ProductForm   # we'll create this form

def product_list(request):
    products = Product.objects.all()
    return render(request, 'aproduct.html', {'products': products})

def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'product_edit.html', {'form': form, 'product': product})

def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect('product_list')
    return render(request, 'product_confirm_delete.html', {'product': product})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Category
from .forms import CategoryForm

# ✅ Category List View
def category_list(request):
    categories = Category.objects.all()
    return render(request, "acategory.html", {"categories": categories})


def order_list(request):
    orders = Ordermodel.objects.all()
    return render(request, "aorders.html", {"orders": orders})

# ✅ Add Category View
def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added successfully.")
            return redirect("category_list")
    else:
        form = CategoryForm()
    return render(request, "category_form.html", {"form": form, "title": "Add Category"})

# ✅ Edit Category View
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category updated successfully.")
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "category_form.html", {"form": form, "title": "Edit Category"})

# ✅ Delete Category View
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    messages.success(request, "Category deleted successfully.")
    return redirect("category_list")

def user_list(request):
    users = UserRegister.objects.all()
    return render(request, "ausers.html", {"users": users})

from django.shortcuts import render
from django.utils.dateparse import parse_date
from .models import Ordermodel

def order_list(request):
    orders = Ordermodel.objects.all().order_by('-orderDate')  # latest first

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if start_date and end_date:
        try:
            start = parse_date(start_date)
            end = parse_date(end_date)

            if start and end:
                orders = orders.filter(orderDate__date__range=(start, end))
        except Exception as e:
            print("Date filter error:", e)

    return render(request, 'order_list.html', {'orders': orders})


from django.shortcuts import render
from .models import Feedback

def feedback_list(request):
    feedbacks = Feedback.objects.all()
    return render(request, "feedback_list.html", {"feedbacks": feedbacks})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def admin_profile(request):
    # Get the logged-in user (admin)
    admin_user = request.user
    return render(request, 'aprofile.html', {'admin_user': admin_user})

from django.shortcuts import render, redirect
from .forms import ProductForm

def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('product_list')  # back to product list
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django import forms

# Form for editing profile
class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

@login_required
def admin_profile(request):
    admin_user = request.user
    return render(request, 'aprofile.html', {'admin_user': admin_user})

@login_required
def edit_admin_profile(request):
    admin_user = request.user
    if request.method == 'POST':
        form = AdminProfileForm(request.POST, instance=admin_user)
        if form.is_valid():
            form.save()
            return redirect('admin_profile')  # back to profile page
    else:
        form = AdminProfileForm(instance=admin_user)
    return render(request, 'edit_admin_profile.html', {'form': form})


from django.shortcuts import render, get_object_or_404
from .models import UserRegister, Ordermodel

def user_orders(request, user_id):
    user = get_object_or_404(UserRegister, id=user_id)
    orders = Ordermodel.objects.filter(userId=str(user.id))

    return render(request, 'userorder.html', {
        'user': user,
        'orders': orders
    })


from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Ordermodel

def toggle_delivered(request, order_id):
    order = get_object_or_404(Ordermodel, id=order_id)
    order.delivered = not order.delivered  # ✅ toggle status
    order.save()
    messages.success(request, f"Order {order.id} marked as {'Delivered' if order.delivered else 'Not Delivered'}.")
    return redirect('order_list')  # Replace with your order list page name


from django.shortcuts import redirect, get_object_or_404
from .models import Ordermodel

from django.core.mail import send_mail
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from .models import Ordermodel

def update_order_status(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Ordermodel, id=order_id)
        new_status = request.POST.get("status")

        valid_transitions = {
            "Pending": ["Shipped", "Cancelled"],
            "Shipped": ["Out for Delivery", "Cancelled"],
            "Out for Delivery": ["Delivered", "Cancelled"],
            "Delivered": [],
            "Cancelled": []
        }

        if new_status not in valid_transitions.get(order.status, []):
            messages.error(request, f"Invalid status change from {order.status} to {new_status}")
            return redirect("order_list")

        old_status = order.status
        order.status = new_status
        order.save()

        # ✅ Send Email
        subject = f"Order Status Update - Order #{order.id}"
        message = f"""
Hello {order.userName},

Your order status has been updated.

Previous Status: {old_status}
New Status: {new_status}

You can log in to track your order.

Thank you for shopping with us!
- LaceUp Team
"""
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [order.userEmail],
                fail_silently=False,
            )
            messages.success(request, f"Status updated to {new_status} and email sent.")
        except Exception as e:
            messages.warning(request, f"Status updated to {new_status}, but email could not be sent. ({e})")

    return redirect("order_list")


import csv
from django.http import HttpResponse
from .models import Ordermodel


def export_orders_csv(request):
    # Create the HttpResponse object with CSV header
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="orders.csv"'

    writer = csv.writer(response)

    # Write header row
    writer.writerow([
        "User ID", "User Name", "Contact", "Product", "Size",
        "Quantity", "Order Amount", "Payment Method",
        "Transaction ID", "Order Date", "Status"
    ])

    # Write data rows
    orders = Ordermodel.objects.all()
    for order in orders:
        writer.writerow([
            order.userId,
            order.userName,
            order.userContact,
            order.productid,
            order.selected_size,
            order.productqty,
            order.orderAmount,
            order.paymentMethod,
            order.transactionId,
            order.orderDate.strftime("%Y-%m-%d %H:%M"),
            order.status
        ])

    return response

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from .models import Ordermodel

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from django.shortcuts import get_object_or_404
from .models import Ordermodel, Product

def download_invoice(request, order_id):
    order = get_object_or_404(Ordermodel, id=order_id)

    # ✅ Safely fetch product object (if productid is saved as ID or string)
    try:
        product = Product.objects.get(id=order.productid)
        product_name = product.name
    except Product.DoesNotExist:
        product_name = "[Deleted Product]"

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    p.setTitle(f"Invoice #{order.id}")

    # Title
    p.setFont("Helvetica-Bold", 20)
    p.drawString(200, 800, "INVOICE")

    # Order Details
    p.setFont("Helvetica", 12)
    p.drawString(50, 760, f"Invoice No: {order.id}")
    p.drawString(50, 740, f"Order Date: {order.orderDate.strftime('%Y-%m-%d %H:%M')}")
    p.drawString(50, 720, f"Customer: {order.userName}")
    p.drawString(50, 700, f"Contact: {order.userContact}")
    p.drawString(50, 680, f"Product: {product_name}")
    p.drawString(50, 660, f"Size: {order.selected_size}")
    p.drawString(50, 640, f"Quantity: {order.productqty}")
    p.drawString(50, 620, f"Payment Method: {order.paymentMethod}")
    p.drawString(50, 600, f"Transaction ID: {order.transactionId}")
    p.drawString(50, 580, f"Total Amount: ₹{order.orderAmount}")

    # Footer
    p.setFont("Helvetica-Oblique", 10)
    p.drawString(50, 550, "Thank you for shopping with LaceUp!")

    p.showPage()
    p.save()
    return response


from django.shortcuts import render
from django.db.models import Sum, Count
from .models import Ordermodel, Product

from django.shortcuts import render
from django.db.models import Sum, Count
from .models import Ordermodel, Product

def product_report(request):
    # Step 1: Prepare a dictionary to aggregate data per product
    report_dict = {}

    user_orders = Ordermodel.objects.all()

    for order in user_orders:
        product_ids = order.productid.split(',')  # split multiple IDs
        qty_list = order.productqty.split(',') if order.productqty else []

        for idx, pid in enumerate(product_ids):
            pid = pid.strip()
            qty = int(qty_list[idx]) if idx < len(qty_list) else 1
            revenue_per_product = order.orderAmount // len(product_ids)  # approximate revenue per product

            if pid not in report_dict:
                try:
                    product_obj = Product.objects.get(id=int(pid))
                    product_name = product_obj.name
                except Product.DoesNotExist:
                    product_name = f"Unknown (ID {pid})"

                report_dict[pid] = {
                    "product_name": product_name,
                    "total_orders": 1,
                    "total_quantity": qty,
                    "total_revenue": revenue_per_product,
                }
            else:
                report_dict[pid]["total_orders"] += 1
                report_dict[pid]["total_quantity"] += qty
                report_dict[pid]["total_revenue"] += revenue_per_product

    # Convert dict to list
    report = list(report_dict.values())

    return render(request, "productreport.html", {"report": report})


from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Cart, CartItem, UserRegister

# helper function to fetch logged-in user from session
def get_logged_in_user(request):
    email = request.session.get("email")
    if not email:
        return None
    try:
        return UserRegister.objects.get(email=email)
    except UserRegister.DoesNotExist:
        return None







def cart_view(request):
    user = get_logged_in_user(request)
    if not user:
        return redirect("userlogin")

    cart, created = Cart.objects.get_or_create(user=user)
    items = cart.cartitem_set.all()
    total = cart.total_price()

    return render(request, "cart.html", {"cart": cart, "items": items, "total": total})


def remove_from_cart(request, item_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("userlogin")

    item = get_object_or_404(CartItem, id=item_id, cart__user=user)
    item.delete()
    return redirect("cart")


def update_cart(request, item_id):
    user = get_logged_in_user(request)
    if not user:
        return redirect("userlogin")

    item = get_object_or_404(CartItem, id=item_id, cart__user=user)
    if request.method == "POST":
        qty = int(request.POST.get("quantity", 1))
        if qty > 0:
            item.quantity = qty
            item.save()
        else:
            item.delete()
    return redirect("cart")

# views.py
from django.shortcuts import render, redirect
from django.http import HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.conf import settings
import razorpay

from .models import UserRegister, CartItem, Ordermodel

# Razorpay Setup
RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))


# ✅ Checkout Page
from .models import UserAddress

from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest
from .models import *
import razorpay

client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.conf import settings
import razorpay

from .models import UserRegister, CartItem, Cart, Ordermodel, UserAddress, Coupon

# Razorpay Setup
RAZOR_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "")
RAZOR_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "")
client = razorpay.Client(auth=(RAZOR_KEY_ID, RAZOR_KEY_SECRET))


# Helper to get logged-in user
def get_logged_in_user(request):
    email = request.session.get("email")
    if not email:
        return None
    try:
        return UserRegister.objects.get(email=email)
    except UserRegister.DoesNotExist:
        return None


# -------- CART CHECKOUT VIEW --------
def checkout(request):
    user = get_logged_in_user(request)
    if not user:
        return redirect("userlogin")

    cart_items = CartItem.objects.filter(cart__user=user)
    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    total_amount = sum(item.subtotal() for item in cart_items)
    coupons = Coupon.objects.filter(active=True)
    saved_addresses = UserAddress.objects.filter(user=user)

    if request.method == "POST":
        # -------- ADDRESS --------
        address_option = request.POST.get("address_option")
        saved_address_id = request.POST.get("saved_address_id")
        label = request.POST.get("new_label", "Home")
        payment_method = request.POST.get("payment_method")
        final_total = float(request.POST.get("final_total", total_amount))

        # --- Resolve address ---
        address = None
        if address_option == "saved" and saved_address_id:
            addr = UserAddress.objects.get(id=saved_address_id)
            address = f"{addr.street}, {addr.city}, {addr.state}, {addr.country}, {addr.pincode}"
        elif address_option == "alternate":
            street = request.POST.get("street")
            city = request.POST.get("city")
            state = request.POST.get("state")
            country = request.POST.get("country")
            pincode = request.POST.get("pincode")
            if not all([street, city, state, country, pincode]):
                messages.error(request, "Please fill all address fields.")
                return redirect("checkout")
            new_addr = UserAddress.objects.create(
                user=user,
                label=label,
                street=street,
                city=city,
                state=state,
                country=country,
                pincode=pincode
            )
            address = f"{street}, {city}, {state}, {country}, {pincode}"

        if not address:
            messages.error(request, "Please select or add an address.")
            return redirect("checkout")

        # Save in session for Razorpay
        request.session["checkout_address"] = address
        request.session["checkout_total"] = final_total

        # Combine product info
        product_ids = ",".join(str(item.product.id) for item in cart_items)
        product_qtys = ",".join(str(item.quantity) for item in cart_items)

        # -------- PAYMENT --------
        if payment_method == "COD":
            Ordermodel.objects.create(
                user=user,
                productid=product_ids,
                productqty=product_qtys,
                selected_size="",
                userId=user.id,
                userName=user.name,
                userEmail=user.email,
                userContact=user.phone,
                address=address,
                orderAmount=final_total,
                paymentMethod="Cash on Delivery",
                transactionId="COD"
            )
            cart_items.delete()
            messages.success(request, "Order placed successfully via COD.")
            return render(request, "payment_success.html")

        elif payment_method == "Online":
            amount_paisa = int(final_total * 100)
            order = client.order.create({
                "amount": amount_paisa,
                "currency": "INR",
                "payment_capture": 1
            })
            request.session["razorpay_order_id"] = order["id"]
            return redirect("razorpayView")

    return render(request, "checkout.html", {
        "items": cart_items,
        "total": total_amount,
        "user": user,
        "coupons": coupons,
        "addresses": saved_addresses
    })


# -------- RAZORPAY POPUP VIEW --------
def razorpayView(request):
    user = get_logged_in_user(request)
    if not user or "razorpay_order_id" not in request.session:
        return redirect("checkout")

    order_amount = request.session.get("checkout_total", 0)
    razorpay_order_id = request.session["razorpay_order_id"]

    context = {
        "razorpay_merchant_key": RAZOR_KEY_ID,
        "razorpay_amount": int(order_amount * 100),
        "currency": "INR",
        "razorpay_order_id": razorpay_order_id,
        "user": user,
        "callback_url": "/user-payment/"
    }
    return render(request, "razorpayDemo.html", context)


# -------- RAZORPAY PAYMENT HANDLER --------
@csrf_exempt
def user_payment(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Invalid request")

    try:
        payment_id = request.POST.get("razorpay_payment_id")
        razorpay_order_id = request.POST.get("razorpay_order_id")
        signature = request.POST.get("razorpay_signature")

        params_dict = {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        }

        # Verify signature
        client.utility.verify_payment_signature(params_dict)

        # Save order
        user = get_logged_in_user(request)
        cart_items = CartItem.objects.filter(cart__user=user)
        address = request.session.get("checkout_address")
        total_amount = request.session.get("checkout_total", sum(item.subtotal() for item in cart_items))

        product_ids = ",".join(str(item.product.id) for item in cart_items)
        product_qtys = ",".join(str(item.quantity) for item in cart_items)

        Ordermodel.objects.create(
            user=user,
            productid=product_ids,
            productqty=product_qtys,
            selected_size="",
            userId=user.id,
            userName=user.name,
            userEmail=user.email,
            userContact=user.phone,
            address=address,
            orderAmount=total_amount,
            paymentMethod="Online Payment",
            transactionId=payment_id
        )

        cart_items.delete()

        # Clear session
        for key in ["checkout_address", "checkout_total", "razorpay_order_id"]:
            request.session.pop(key, None)

        messages.success(request, "Payment successful! Order placed.")
        return render(request, "payment_success.html")

    except Exception as e:
        print("Payment Failed:", e)
        messages.error(request, "Payment verification failed.")
        return redirect("checkout")

@csrf_exempt
def user_payment(request):
    if request.method == "POST":
        try:
            payment_id = request.POST.get('razorpay_payment_id')
            razorpay_order_id = request.POST.get('razorpay_order_id')
            signature = request.POST.get('razorpay_signature')

            params_dict = {
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }
            client.utility.verify_payment_signature(params_dict)

            user = UserRegister.objects.get(email=request.session['email'])
            cart_items = CartItem.objects.filter(cart__user=user)
            address = request.session.get('checkout_address')
            total_amount = request.session.get('checkout_total', sum(item.subtotal() for item in cart_items))

            # ✅ Combine all products into single order
            product_ids = ','.join(str(item.product.id) for item in cart_items)
            product_qtys = ','.join(str(item.quantity) for item in cart_items)

            Ordermodel.objects.create(
                user=user,
                productid=product_ids,
                productqty=product_qtys,
                selected_size="",
                userId=user.id,
                userName=user.name,
                userEmail=user.email,
                userContact=user.phone,
                address=address,
                orderAmount=total_amount,
                paymentMethod="Online Payment",
                transactionId=payment_id
            )

            cart_items.delete()
            for key in ['checkout_address', 'checkout_total', 'razorpay_order_id']:
                request.session.pop(key, None)

            return render(request, "payment_success.html")

        except Exception as e:
            print("Payment Failed:", e)
            return HttpResponseBadRequest("Payment Failed")
    return HttpResponseBadRequest("Invalid request")






from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import CartItem

def update_cart(request, item_id):
    user_email = request.session.get("email")
    if not user_email:
        return redirect("userlogin")

    user = get_object_or_404(UserRegister, email=user_email)
    cart = get_object_or_404(Cart, user=user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, f"Updated {cart_item.product.name} quantity.")
        else:
            cart_item.delete()
            messages.success(request, f"{cart_item.product.name} removed from cart.")

    return redirect("cart")


def remove_from_cart(request, item_id):
    user_email = request.session.get("email")
    if not user_email:
        return redirect("userlogin")

    user = get_object_or_404(UserRegister, email=user_email)
    cart = get_object_or_404(Cart, user=user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

    messages.success(request, f"{cart_item.product.name} removed from cart.")
    cart_item.delete()
    return redirect("cart")



from django.http import JsonResponse
from .models import Coupon

from django.http import JsonResponse
from .models import Coupon

def apply_coupon(request):
    code = request.GET.get("code", "").strip()
    amount = float(request.GET.get("amount", 0))

    try:
        coupon = Coupon.objects.get(code__iexact=code, active=True)
    except Coupon.DoesNotExist:
        return JsonResponse({"valid": False, "message": "Invalid coupon code."})

    if amount < coupon.min_amount:
        return JsonResponse({
            "valid": False,
            "message": f"Minimum order amount ₹{coupon.min_amount} required."
        })

    if coupon.discount_type == "percent":
        discount = round(amount * (coupon.discount_value / 100), 2)
    else:
        discount = min(amount, coupon.discount_value)

    new_total = round(amount - discount, 2)

    return JsonResponse({
        "valid": True,
        "discount": discount,
        "new_total": new_total,
    })

