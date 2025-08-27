
from django.shortcuts import render, get_object_or_404,redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib import messages
from .models import Hotel, Booking , Review
from hotel.forms import ReviewForm
from django.db.models import Count, Sum
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.timezone import now
from datetime import timedelta


def hotel_detail(request, pk):
    hotel = get_object_or_404(hotel, pk=pk)
    return render(request, 'hotel/hotel_detail.html', {'hotel': hotel})

@login_required
def book_hotel(request, hotel_id):
    hotel = get_object_or_404(Hotel, pk=hotel_id)
    user = request.user

    if user.balance < hotel.price:
        messages.error(request, "You don't have enough balance to book this hotel.")
        return redirect('hotel_detail', pk=hotel_id)

    user.balance -= hotel.price
    user.save()

    booking = Booking.objects.create(hotel=hotel, user=user)
    booking.save()

    send_mail(
        subject='Hotel Booking Confirmation',
        message=f'Hi {user.username},\n\nYou have successfully booked {hotel.name}.',
        from_email='reachhome@admin.com',
        recipient_list=[user.email],
        fail_silently=False,
    )

    messages.success(request, f'Hotel booked successfully! A confirmation email has been sent to {user.email}.')
    return redirect('hotel_detail', pk=hotel_id)

@login_required
def add_review(request, hotel_id):
    hotel = get_object_or_404(Hotel, pk=hotel_id)
    has_booked = Booking.objects.filter(user=request.user, hotel=hotel).exists()
    
    if not has_booked:
        messages.error(request, "You can only review hotels you've booked.")
        return redirect('hotel_detail', pk=hotel_id)

    if Review.objects.filter(user=request.user, hotel=hotel).exists():
        messages.error(request, "You have already reviewed this hotel.")
        return redirect('hotel_detail', pk=hotel_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.hotel = hotel
            review.save()
            messages.success(request, "Review added.")
            return redirect('hotel_detail', pk=hotel_id)
    else:
        form = ReviewForm()

    return render(request, 'hotel/review_form.html', {'form': form, 'hotel': hotel})

@login_required
def edit_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id, user=request.user)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Review updated.")
            return redirect('hotel_detail', pk=review.hotel.id)
    else:
        form = ReviewForm(instance=review)

    return render(request, 'hotel/review_form.html', {'form': form, 'hotel': review.hotel})

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id, user=request.user)
    hotel_id = review.hotel.id
    review.delete()
    messages.success(request, "Review deleted.")
    return redirect('hotel_detail', pk=hotel_id)

@staff_member_required
def admin_dashboard(request):
    today = now().date()
    start_of_month = today.replace(day=1)
    last_month = (start_of_month - timedelta(days=1)).replace(day=1)
    end_of_last_month = start_of_month - timedelta(days=1)


    last_7_days = today - timedelta(days=7)
    last_30_days = today - timedelta(days=30)

    bookings_last_week = Booking.objects.filter(booked_at__date__gte=last_7_days).count()
    bookings_last_month = Booking.objects.filter(booked_at__date__gte=last_30_days).count()


    top_hotels = (
        Booking.objects.values('hotel__name')
        .annotate(bookings=Count('id'))
        .order_by('-bookings')[:5]
    )

    top_users = (
        Booking.objects.values('user__username')
        .annotate(bookings=Count('id'))
        .order_by('-bookings')[:5]
    )

    current_month_sales = Booking.objects.filter(
        booked_at__date__gte=start_of_month
    ).aggregate(total=Sum('hotel__price'))['total'] or 0

    previous_month_sales = Booking.objects.filter(
        booked_at__date__range=(last_month, end_of_last_month)
    ).aggregate(total=Sum('hotel__price'))['total'] or 0

    return render(request, 'hotels/admin_dashboard.html', {
        'bookings_last_week': bookings_last_week,
        'bookings_last_month': bookings_last_month,
        'top_hotels': top_hotels,
        'top_users': top_users,
        'current_month_sales': current_month_sales,
        'previous_month_sales': previous_month_sales,
    })
