from django.test import TestCase, Client
from django.urls import reverse
from .models import User, Category, Application


class DesignStudioSimpleTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser('admin', 'admin@mail.ru', 'admin', fio='Админ')
        self.user = User.objects.create_user('ivanov', 'ivanov@mail.ru', 'ivanov123', fio='Иванов Иван')
        self.category = Category.objects.create(name='3D-дизайн')

    def test_registration_validation(self):
        # Проверка кириллицы в ФИО
        response = self.client.post(reverse('register'), {
            'fio': 'John Doe',
            'username': 'johndoe',
            'email': 'john@mail.ru',
            'password': 'pass',
            'password_confirm': 'pass',
            'agree': 'on'
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'fio', 'ФИО должно содержать только кириллицу, дефис и пробелы')

    def test_delete_only_new_request(self):
        # Пользователь не может удалить заявку в статусе «Выполнено»
        self.client.login(username='ivanov', password='ivanov123')
        app = Application.objects.create(
            user=self.user,
            title='Тест комната',
            description='Описание',
            category=self.category,
            photo='photos/test.png',
            status='completed'
        )
        response = self.client.post(reverse('application_delete', args=[app.pk]))
        self.assertEqual(response.status_code, 302)
        # Заявка не должна быть удалена
        self.assertTrue(Application.objects.filter(pk=app.pk).exists())
