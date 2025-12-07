from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Event
from datetime import date
from django.contrib.messages import get_messages
from django.utils import timezone

class HomeViewsTestCase(TestCase):

    def setUp(self):
        # Regular user
        self.user = User.objects.create_user(username='testuser', password='testpass')
        # Staff user
        self.staff_user = User.objects.create_user(username='staffuser', password='staffpass', is_staff=True)
        # Sample event
        self.event = Event.objects.create(
            title='Sample Event',
            description='Sample Description',
            date=date.today(),
            time=timezone.now().time(),
            location='Sample Location'
        )
        self.client = Client()
    # Test cases
    def test_home_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.event.title)

    def test_register_get(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_register_post_existing_username(self):
        response = self.client.post(reverse('register'), {'username': 'testuser', 'password': '123'})
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Username already exists" in str(m) for m in messages))

    def test_register_post_success(self):
        response = self.client.post(reverse('register'), {'username': 'newuser', 'password': '123'})
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_get(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_login_post_invalid(self):
        response = self.client.post(reverse('login'), {'username': 'wrong', 'password': 'wrong'})
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Invalid username or password." in str(m) for m in messages))

    def test_login_post_success(self):
        response = self.client.post(reverse('login'), {'username': 'testuser', 'password': 'testpass'})
        self.assertRedirects(response, reverse('home'))

    def test_logout_user(self):
        self.client.login(username='testuser', password='testpass')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_admin_dashboard_non_staff(self):
        self.client.login(username='testuser', password='testpass')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_admin_dashboard_staff(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.event.title)

    def test_create_event_get(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.get(reverse('create_event'))
        self.assertEqual(response.status_code, 200)

    def test_create_event_post_invalid(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.post(reverse('create_event'), {
            'title': '',  # missing
            'description': 'Some description',
            'date': date.today().strftime('%Y-%m-%d'),
            'time': '12:00',
            'location': 'Some Location'
        })
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertTrue(form.errors)
        self.assertIn('title', form.errors)
        self.assertEqual(form.errors['title'][0], 'This field is required.')

    def test_create_event_post_valid(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.post(reverse('create_event'), {
            'title': 'New Event',
            'description': 'Description',
            'date': date.today().strftime('%Y-%m-%d'),
            'time': '12:00',
            'location': 'Location'
        })
        self.assertRedirects(response, reverse('admin_dashboard'))
        self.assertTrue(Event.objects.filter(title='New Event').exists())

    def test_update_event_get(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.get(reverse('update_event', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)

    def test_update_event_post_invalid(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.post(reverse('update_event', args=[self.event.id]), {
            'title': '',
            'description': 'Updated description',
            'date': date.today().strftime('%Y-%m-%d'),
            'time': '12:00',
            'location': 'Updated Location'
        })
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertTrue(form.errors)
        self.assertIn('title', form.errors)
        self.assertEqual(form.errors['title'][0], 'This field is required.')

    def test_update_event_post_valid(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.post(reverse('update_event', args=[self.event.id]), {
            'title': 'Updated Event',
            'description': 'Updated Description',
            'date': date.today().strftime('%Y-%m-%d'),
            'time': '15:00',
            'location': 'Updated Location'
        })
        self.assertRedirects(response, reverse('admin_dashboard'))
        self.event.refresh_from_db()
        self.assertEqual(self.event.title, 'Updated Event')
        self.assertEqual(self.event.description, 'Updated Description')
        self.assertEqual(self.event.location, 'Updated Location')
        self.assertEqual(self.event.time.strftime('%H:%M'), '15:00')
        self.assertEqual(self.event.date, date.today())

    def test_delete_event_get(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.get(reverse('delete_event', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.event.title)

    def test_delete_event_post(self):
        self.client.login(username='staffuser', password='staffpass')
        response = self.client.post(reverse('delete_event', args=[self.event.id]))
        self.assertRedirects(response, reverse('admin_dashboard'))
        self.assertFalse(Event.objects.filter(id=self.event.id).exists())
