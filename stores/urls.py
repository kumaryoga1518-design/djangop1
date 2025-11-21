from django.urls import path
from . import views
from .views import ProductListView
from . import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView




urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Auth
    path("login/", views.login_view, name="login"),
    path("logout/", LogoutView.as_view(next_page="login"), name="logout"),
    path("signup/", views.signup, name="signup"),

    # Cart
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:product_id>/", views.update_cart, name="update_cart"),

    # Checkout
    path("checkout/", views.checkout, name="checkout"),

    # # Razorpay
    # path("payment/", views.payment, name="payment"),
    # path("payment/success/", views.payment_success, name="payment_success"),
    # path("payment/failure/", views.payment_failure, name="payment_failure"),
    path('payment_success/', views.payment_success, name='payment_success'),

    # Products
    path("products/", views.product_list, name="products"),

    # Password reset
    path("password_reset/", auth_views.PasswordResetView.as_view(), name="password_reset"),
    path("password_reset/done/", auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
]