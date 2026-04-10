from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        abstract = True

class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Аватар")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")
    
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
    
    def __str__(self):
        return self.username

class Destination(TimeStampedModel):
    name = models.CharField(max_length=200, verbose_name="Название")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    description = models.TextField(verbose_name="Описание")
    image = models.ImageField(upload_to='destinations/', blank=True, null=True, verbose_name="Изображение")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за день")
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, verbose_name="Рейтинг")
    
    class Meta:
        verbose_name = "Направление"
        verbose_name_plural = "Направления"
    
    def __str__(self):
        return f"{self.name}, {self.country}"

class Booking(TimeStampedModel):
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Пользователь")
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, verbose_name="Направление")
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Общая стоимость", null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    notes = models.TextField(blank=True, verbose_name="Примечания")
    
    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
    
    def __str__(self):
        return f"Бронь {self.user.username} - {self.destination.name}"
    
    # ДОБАВЬТЕ ЭТОТ МЕТОД
    def save(self, *args, **kwargs):
        # Автоматический расчет стоимости
        if self.start_date and self.end_date and self.destination:
            days = (self.end_date - self.start_date).days
            self.total_price = days * self.destination.price_per_day
        super().save(*args, **kwargs)

class Review(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Пользователь")
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, verbose_name="Направление")
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name="Оценка")
    comment = models.TextField(verbose_name="Комментарий")
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
    
    def __str__(self):
        return f"Отзыв от {self.user.username} на {self.destination.name}"