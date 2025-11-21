# from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .forms import SignupForm
from .models import Product
from django.views.generic import ListView
from .models import Cart, Product
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import razorpay
from django.conf import settings
import json




# Home
def home(request):
    products = Product.objects.all()
    return render(request, 'stores/home.html', {'products': products})

# Static pages
def about(request):
    return render(request, 'stores/about.html')

def contact(request):
    return render(request, 'stores/contact.html')

# Auth
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")   # redirect after successful login
        else:
            context = {"error": "Invalid username or password"}
            return render(request, "stores/login.html", context)

    # GET request → just show the login form
    context = {}
    return render(request, "stores/login.html", context)



def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'stores/signup.html', {'form': form})

# Cart (session-based)
def add_to_cart(request, product_id):
    cart = request.session.get("cart", {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session["cart"] = cart
    messages.success(request, "Item added to cart!")
    return redirect("cart")


def cart_item_count(request):
    cart = request.session.get('cart', {})
    return {'cart_count': sum(cart.values())}





# Products
class ProductListView(ListView):
    model = Product
    template_name = 'stores/product_list.html'
    context_object_name = 'products'


def product_list(request):
    products = Product.objects.all()
    return render(request, "stores/products.html", {"products": products})



def cart_view(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total_price = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity
        total_price += subtotal
        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return render(request, "stores/cart.html", {
        "cart_items": cart_items,
        "total_price": total_price,
    })


def update_cart(request, product_id):
    cart = request.session.get("cart", {})
    product_id = str(product_id)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "increase":
            cart[product_id] = cart.get(product_id, 0) + 1
        elif action == "decrease":
            if cart.get(product_id, 0) > 1:
                cart[product_id] -= 1
        request.session["cart"] = cart

    return redirect("cart")


def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})
    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]
        request.session["cart"] = cart

    return redirect("cart")

def payment_success(request):
    # Example: fetch from session, cart, or Razorpay response
    user_name = request.user.username  # if user is logged in
    total_price = request.session.get('cart_total', 0)  # or however you store it
    razorpay_order_id = request.GET.get('order_id')
    razorpay_payment_id = request.GET.get('payment_id')

    context = {
        'user_name': user_name,
        'total_price': total_price,
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
    }
    return render(request, 'stores/payment_success.html', context)



def checkout(request):
    cart = request.session.get('cart', {})  # cart is a dict {product_id: quantity}

    total_price = 0
    cart_items = []

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            item_total = product.price * quantity
            total_price += item_total
            cart_items.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'total': item_total,
            })
        except Product.DoesNotExist:
            pass  # skip invalid product IDs

    # Razorpay expects amount in paise (multiply INR by 100)
    razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    razorpay_amount = int(total_price * 100)

    razorpay_order = razorpay_client.order.create({
        "amount": razorpay_amount,
        "currency": "INR",
        "payment_capture": "1"
    })

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
        "razorpay_amount": razorpay_amount,
        "razorpay_order_id": razorpay_order["id"],
        "user_name": request.user.get_full_name(),
        "user_email": request.user.email,
    }
    return render(request, "stores/checkout.html", context)

