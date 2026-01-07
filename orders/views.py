from django.core.mail import send_mail
from django.views.generic import TemplateView
from django.shortcuts import redirect, get_object_or_404, render
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from core.models import MenuItem
from .models import Order, OrderItem
import stripe
from django.conf import settings
from django.views.generic import View

stripe.api_key = settings.STRIPE_SECRET_KEY


class AddToCartView(View):
    def post(self, request, item_id):
        item = get_object_or_404(MenuItem, id=item_id)
        cart = request.session.get('cart', {})

        cart_item_id = str(item_id)
        if cart_item_id in cart:
            cart[cart_item_id]['quantity'] += 1
        else:
            cart[cart_item_id] = {
                'id': item.id,
                'name': item.name,
                'price': str(item.price),
                'quantity': 1,
                'image': item.image.url if item.image else None
            }

        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, f"{item.name} добавлено в корзину!")
        return redirect('core:menu')


class CartView(TemplateView):
    template_name = 'orders/cart.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = self.request.session.get('cart', {})
        items = []
        total = 0
        for data in cart.values():
            subtotal = float(data['price']) * data['quantity']
            items.append({
                'name': data['name'],
                'price': data['price'],
                'quantity': data['quantity'],
                'subtotal': subtotal,
                'image': data['image']
            })
            total += subtotal
        context['cart_items'] = items
        context['total'] = total
        context['is_authenticated'] = self.request.user.is_authenticated
        return context


class CheckoutView(View):
    def get(self, request):
        cart = request.session.get('cart', {})
        if not cart:
            messages.error(request, 'Корзина пуста')
            return redirect('core:menu')  # или 'orders:cart'

        total = sum(float(data['price']) * data['quantity'] for data in cart.values())

        context = {
            'cart': cart,
            'total': total,
            'is_authenticated': request.user.is_authenticated,
        }
        return render(request, 'orders/checkout.html', context)

    def post(self, request):
        cart = request.session.get('cart', {})
        if not cart:
            messages.error(request, 'Корзина пуста')
            return redirect('core:menu')

        delivery_type = request.POST.get('delivery_type', 'pickup')
        submit_type = request.POST.get('submit_order')

        if not request.user.is_authenticated:
            payment_type = 'online'
        else:
            payment_type = request.POST.get('payment_type', 'on_site')

        if delivery_type == 'delivery' and payment_type != 'online':
            messages.error(request, 'При доставке возможна только онлайн-оплата')
            return redirect('orders:checkout')

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            name=(request.user.get_full_name() if request.user.is_authenticated else request.POST.get('name',
                                                                                                      '')).strip(),
            phone=(
                request.user.phone_number if request.user.is_authenticated else request.POST.get('phone', '')).strip(),
            email=(request.user.email if request.user.is_authenticated else request.POST.get('email', '')).strip(),
            delivery_type=delivery_type,
            payment_type=payment_type,
            address=request.POST.get('address', '').strip() if delivery_type == 'delivery' else '',
        )

        for data in cart.values():
            menu_item = MenuItem.objects.get(id=data['id'])
            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=data['quantity'],
                price=data['price']
            )

        order.update_total()
        order.status = 'paid' if payment_type == 'online' else 'new'
        order.save()

        if payment_type == 'online' or submit_type == 'pay':
            line_items = []
            for data in cart.values():
                line_items.append({
                    'price_data': {
                        'currency': 'rub',
                        'product_data': {'name': data['name']},
                        'unit_amount': int(float(data['price']) * 100),
                    },
                    'quantity': data['quantity'],
                })

            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=request.build_absolute_uri(reverse('orders:order_success')) + f'?order_id={order.id}',
                cancel_url=request.build_absolute_uri(reverse('orders:cart')),
                metadata={'order_id': str(order.id)},
            )
            order.stripe_session_id = session.id
            order.save()

            if 'cart' in request.session:
                del request.session['cart']
                request.session.modified = True

            return redirect(session.url, code=303)

        if 'cart' in request.session:
            del request.session['cart']
            request.session.modified = True

        send_mail(
            subject='Заказ подтверждён — Senza Fretta',
            message=f"Ваш заказ #{order.id} успешно оформлен!\n\n"
                    f"Итого: {order.total_price} ₽\n"
                    f"Тип получения: {order.get_delivery_type_display()}\n"
                    f"Оплата: {order.get_payment_type_display()}\n\n"
                    f"Мы свяжемся с вами для подтверждения.",
            from_email='no-reply@senzafretta.ru',
            recipient_list=[order.email],
            fail_silently=True,
        )

        messages.success(request, f'Заказ #{order.id} успешно оформлен! Мы свяжемся с вами.')
        return redirect('orders:order_success')


class ClearCartView(View):
    def post(self, request):
        if 'cart' in request.session:
            del request.session['cart']
        return redirect('orders:cart')


class CreateCheckoutSessionView(View):
    def post(self, request):
        cart = request.session.get('cart', {})
        line_items = []
        for item_id, data in cart.items():
            line_items.append({
                'price_data': {
                    'currency': 'rub',
                    'product_data': {
                        'name': data['name'],
                    },
                    'unit_amount': int(float(data['price']) * 100),
                },
                'quantity': data['quantity'],
            })

        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=request.build_absolute_uri(reverse_lazy('home')) + '?payment=success',
            cancel_url=request.build_absolute_uri(reverse_lazy('orders:cart')),
        )
        return redirect(session.url, code=303)
