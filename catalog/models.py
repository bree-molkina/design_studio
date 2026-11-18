import os
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


def validate_image_file(value):
    ext = os.path.splitext(value.name)[1].lower()
    valid_exts = ['.jpg', '.jpeg', '.png', '.bmp']
    if ext not in valid_exts:
        raise ValidationError('Допустимые форматы: jpg, jpeg, png, bmp')
    if value.size > 2 * 1024 * 1024:
        raise ValidationError('Максимальный размер файла — 2 МБ')


class User(AbstractUser):
    fio = models.CharField(max_length=150, verbose_name='ФИО')

    def __str__(self):
        return self.fio or self.username


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Название')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Application(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'Принято в работу'),
        ('completed', 'Выполнено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications', verbose_name='Пользователь')
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='applications', verbose_name='Категория')
    photo = models.ImageField(upload_to='photos/', validators=[validate_image_file], verbose_name='Фото помещения')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    comment = models.TextField(blank=True, null=True, verbose_name='Комментарий администратора')
    design_image = models.ImageField(upload_to='designs/', blank=True, null=True, verbose_name='Изображение дизайна')

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.get_status_display()})'
