from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import User, Category, Application
from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    ApplicationForm,
    AdminStatusForm,
    CategoryForm,
)


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def index(request):
    in_progress_count = Application.objects.filter(status='in_progress').count()
    completed_apps = Application.objects.filter(status='completed').order_by('-created_at')[:4]

    context = {
        'in_progress_count': in_progress_count,
        'completed_apps': completed_apps,
    }
    return render(request, 'index.html', context)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('cabinet')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Регистрация успешна! Добро пожаловать, {user.fio or user.username}!')
            return redirect('cabinet')
        else:
            messages.error(request, 'Пожалуйста, проверьте правильность заполнения полей.')
    else:
        form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_panel')
        return redirect('cabinet')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.username}!')
                if user.is_staff or user.is_superuser:
                    return redirect('admin_panel')
                return redirect('cabinet')
            else:
                messages.error(request, 'Неверный логин или пароль.')
    else:
        form = UserLoginForm()

    return render(request, 'registration/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Вы успешно вышли из профиля.')
    return redirect('index')


@login_required
def cabinet_view(request):
    status_filter = request.GET.get('status', 'all')
    user_apps = Application.objects.filter(user=request.user)

    if status_filter in ['new', 'in_progress', 'completed']:
        user_apps = user_apps.filter(status=status_filter)

    user_apps = user_apps.order_by('-created_at')

    context = {
        'applications': user_apps,
        'status_filter': status_filter,
    }
    return render(request, 'catalog/cabinet.html', context)


@login_required
def create_application_view(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.status = 'new'
            app.save()
            messages.success(request, 'Заявка успешно создана!')
            return redirect('cabinet')
        else:
            messages.error(request, 'Проверьте ошибки при заполнении заявки.')
    else:
        form = ApplicationForm()

    return render(request, 'catalog/application_form.html', {'form': form})


@login_required
def delete_application_view(request, pk):
    app = get_object_or_404(Application, pk=pk, user=request.user)

    if app.status != 'new':
        messages.error(request, 'Запрещено: удалить можно только заявку со статусом «Новая».')
        return redirect('cabinet')

    if request.method == 'POST':
        app.delete()
        messages.success(request, 'Заявка удалена.')
        return redirect('cabinet')

    return render(request, 'catalog/application_confirm_delete.html', {'application': app})


@user_passes_test(is_admin, login_url='login')
def admin_panel_view(request):
    status_filter = request.GET.get('status', 'all')
    all_apps = Application.objects.all()

    if status_filter in ['new', 'in_progress', 'completed']:
        all_apps = all_apps.filter(status=status_filter)

    all_apps = all_apps.order_by('-created_at')
    categories = Category.objects.all()
    category_form = CategoryForm()

    context = {
        'applications': all_apps,
        'categories': categories,
        'category_form': category_form,
        'status_filter': status_filter,
    }
    return render(request, 'catalog/admin_panel.html', context)


@user_passes_test(is_admin, login_url='login')
def admin_change_status_view(request, pk):
    app = get_object_or_404(Application, pk=pk)

    if app.status != 'new':
        messages.error(request, 'Смена статуса возможна только для заявок со статусом «Новая».')
        return redirect('admin_panel')

    if request.method == 'POST':
        form = AdminStatusForm(request.POST, request.FILES)
        if form.is_valid():
            app.status = form.cleaned_data['status']
            if app.status == 'in_progress':
                app.comment = form.cleaned_data['comment']
            elif app.status == 'completed':
                app.design_image = form.cleaned_data['design_image']
            app.save()
            messages.success(request, f'Статус заявки #{app.pk} изменен на «{app.get_status_display()}».')
            return redirect('admin_panel')
    else:
        form = AdminStatusForm()

    return render(request, 'catalog/admin_change_status.html', {'form': form, 'application': app})


@user_passes_test(is_admin, login_url='login')
def admin_add_category_view(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Категория добавлена.')
        else:
            messages.error(request, 'Ошибка при добавлении категории.')
    return redirect('admin_panel')


@user_passes_test(is_admin, login_url='login')
def admin_delete_category_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Категория и привязанные к ней заявки удалены.')
        return redirect('admin_panel')

    return render(request, 'catalog/category_confirm_delete.html', {'category': category})
