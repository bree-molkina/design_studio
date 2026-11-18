import re
import os
from django import forms
from django.core.exceptions import ValidationError
from .models import User, Category, Application


class UserRegistrationForm(forms.ModelForm):
    fio = forms.CharField(
        label='ФИО',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванова Вера Сергеевна'})
    )
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'vera-bree'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'breemolkina@gmail.com'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'})
    )
    password_confirm = forms.CharField(
        label='Повтор пароля',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'})
    )
    agree = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta:
        model = User
        fields = ['fio', 'username', 'email']

    def clean_fio(self):
        fio = self.cleaned_data.get('fio', '').strip()
        if not re.fullmatch(r'^[а-яА-ЯёЁ\s-]+$', fio):
            raise ValidationError('ФИО должно содержать только кириллицу, дефис и пробелы')
        return fio

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not re.fullmatch(r'^[a-zA-Z-]+$', username):
            raise ValidationError('Логин может содержать только латиницу и дефис')
        if User.objects.filter(username=username).exists():
            raise ValidationError('Пользователь с таким логином уже существует')
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            self.add_error('password_confirm', 'Пароли не совпадают')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['title', 'description', 'category', 'photo']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: Дизайн студии 35 кв.м.'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Опишите ваши пожелания к стилю, бюджету и деталям интерьера...'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.FileInput(attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.bmp'}),
        }
        labels = {
            'title': 'Название заявки',
            'description': 'Описание',
            'category': 'Категория',
            'photo': 'Фото помещения или план (до 2 МБ)',
        }


class AdminStatusForm(forms.Form):
    status = forms.ChoiceField(
        label='Новый статус',
        choices=[
            ('in_progress', 'Принято в работу'),
            ('completed', 'Выполнено'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    comment = forms.CharField(
        label='Комментарий',
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Комментарий для статуса «Принято в работу»'})
    )
    design_image = forms.ImageField(
        label='Изображение дизайна',
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.jpg,.jpeg,.png,.bmp'})
    )

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        comment = cleaned_data.get('comment')
        design_image = cleaned_data.get('design_image')

        if status == 'in_progress' and not comment:
            self.add_error('comment', 'Для статуса «Принято в работу» комментарий обязателен')

        if status == 'completed':
            if not design_image:
                self.add_error('design_image', 'Для статуса «Выполнено» необходимо прикрепить изображение дизайна')
            else:
                ext = os.path.splitext(design_image.name)[1].lower()
                if ext not in ['.jpg', '.jpeg', '.png', '.bmp']:
                    self.add_error('design_image', 'Разрешены форматы: jpg, jpeg, png, bmp')

        return cleaned_data


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название категории'})
        }
        labels = {
            'name': 'Название категории'
        }
