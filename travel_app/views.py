from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from .models import Destination, Booking, Review
from .forms import RegistrationForm, LoginForm, BookingForm, ReviewForm
import datetime

# ========== ГЛАВНАЯ СТРАНИЦА ==========
def index(request):
    # Получаем популярные направления ИЗ БАЗЫ ДАННЫХ
    from .models import Destination
    popular_destinations = Destination.objects.all().order_by('-rating')[:4]
    
    # Получаем настройки из cookies
    theme = request.COOKIES.get('theme', 'light')
    language = request.COOKIES.get('language', 'ru')
    last_visited = request.COOKIES.get('last_visited', 'Неизвестно')
    
    # Статистика
    total_destinations = Destination.objects.count()
    total_bookings = Booking.objects.count() if 'Booking' in dir() else 0
    avg_rating = 0
    
    response = render(request, 'travel_app/index.html', {
        'destinations': popular_destinations,
        'theme': theme,
        'language': language,
        'last_visited': last_visited,
        'current_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'total_destinations': total_destinations,
        'total_bookings': total_bookings,
        'avg_rating': avg_rating,
    })
    
    # Устанавливаем cookie с текущим временем посещения
    response.set_cookie('last_visited', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), max_age=30*24*60*60)
    
    return response
# ========== РЕГИСТРАЦИЯ ==========
def register(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('index')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
    else:
        form = RegistrationForm()
    
    return render(request, 'travel_app/register.html', {'form': form})

# ========== ВХОД ==========
def user_login(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {username}!')
                return redirect('index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')
    else:
        form = LoginForm()
    
    return render(request, 'travel_app/login.html', {'form': form})

# ========== ВЫХОД ==========
def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('index')

# ========== СПИСОК НАПРАВЛЕНИЙ С ПОИСКОМ И ФИЛЬТРАЦИЕЙ ==========
def destinations(request):
    # Поиск
    query = request.GET.get('q', '')
    # Сортировка
    sort_by = request.GET.get('sort', 'name')
    
    destinations_list = Destination.objects.all()
    
    # Поиск по названию, стране, городу
    if query:
        destinations_list = destinations_list.filter(
            Q(name__icontains=query) | 
            Q(country__icontains=query) | 
            Q(city__icontains=query)
        )
    
    # Сортировка
    if sort_by == 'price_asc':
        destinations_list = destinations_list.order_by('price_per_day')
    elif sort_by == 'price_desc':
        destinations_list = destinations_list.order_by('-price_per_day')
    elif sort_by == 'rating':
        destinations_list = destinations_list.order_by('-rating')
    else:
        destinations_list = destinations_list.order_by('name')
    
    return render(request, 'travel_app/destinations.html', {
        'destinations': destinations_list,
        'query': query,
        'sort_by': sort_by,
    })

# ========== ДЕТАЛИ НАПРАВЛЕНИЯ ==========
def destination_detail(request, pk):
    destination = get_object_or_404(Destination, pk=pk)
    reviews = Review.objects.filter(destination=destination).order_by('-created_at')
    user_review = None
    
    if request.user.is_authenticated:
        user_review = Review.objects.filter(user=request.user, destination=destination).first()
    
    # Форма бронирования
    if request.method == 'POST' and request.user.is_authenticated:
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.destination = destination
            booking.save()
            messages.success(request, 'Бронирование успешно создано!')
            return redirect('my_bookings')
    else:
        form = BookingForm()
    
    return render(request, 'travel_app/destination_detail.html', {
        'destination': destination,
        'reviews': reviews,
        'user_review': user_review,
        'form': form,
    })

# ========== МОИ БРОНИРОВАНИЯ (ТОЛЬКО ДЛЯ АВТОРИЗОВАННЫХ) ==========
@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'travel_app/my_bookings.html', {'bookings': bookings})

# ========== ОТМЕНА БРОНИРОВАНИЯ ==========
@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status == 'pending':
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Бронирование отменено')
    return redirect('my_bookings')

# ========== ДОБАВЛЕНИЕ ОТЗЫВА ==========
@login_required
def add_review(request, destination_pk):
    destination = get_object_or_404(Destination, pk=destination_pk)
    
    # Проверяем, есть ли уже отзыв
    existing_review = Review.objects.filter(user=request.user, destination=destination).first()
    if existing_review:
        messages.error(request, 'Вы уже оставили отзыв на это направление')
        return redirect('destination_detail', pk=destination_pk)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.destination = destination
            review.save()
            
            # Обновляем рейтинг направления
            avg_rating = Review.objects.filter(destination=destination).aggregate(Avg('rating'))['rating__avg']
            destination.rating = avg_rating
            destination.save()
            
            messages.success(request, 'Спасибо за ваш отзыв!')
            return redirect('destination_detail', pk=destination_pk)
    else:
        form = ReviewForm()
    
    return render(request, 'travel_app/add_review.html', {
        'destination': destination,
        'form': form,
    })

# ========== НАСТРОЙКИ (ТЕМА, ЯЗЫК) ==========
def settings_view(request):
    if request.method == 'POST':
        theme = request.POST.get('theme', 'light')
        language = request.POST.get('language', 'ru')
        
        response = redirect('index')
        response.set_cookie('theme', theme, max_age=30*24*60*60)
        response.set_cookie('language', language, max_age=30*24*60*60)
        
        messages.success(request, 'Настройки сохранены')
        return response
    
    theme = request.COOKIES.get('theme', 'light')
    language = request.COOKIES.get('language', 'ru')
    
    return render(request, 'travel_app/settings.html', {
        'current_theme': theme,
        'current_language': language,
    })

# ========== СТРАНИЦА ПЛАНИРОВАНИЯ ПУТЕШЕСТВИЯ ==========
def travel_plan(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        destination = request.POST.get('destination')
        travel_type = request.POST.get('travel_type')
        
        response = redirect('index')
        response.set_cookie('last_destination', destination, max_age=30*24*60*60)
        response.set_cookie('last_travel_type', travel_type, max_age=30*24*60*60)
        response.set_cookie('user_name', name, max_age=30*24*60*60)
        
        messages.success(request, 'План путешествия сохранен!')
        return response
    
    theme = request.COOKIES.get('theme', 'light')
    return render(request, 'travel_app/travel_plan.html', {'theme': theme})