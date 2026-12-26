from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


User = get_user_model()


class AuthenticationTests(TestCase):

    def setUp(self):

        self.candidate = User.objects.create_user(
            username='candidate_test',
            email='candidate@example.com',
            password='TestPassword@123',
            role='candidate'
        )

        self.recruiter = User.objects.create_user(
            username='recruiter_test',
            email='recruiter@example.com',
            password='TestPassword@123',
            role='recruiter'
        )

    def test_candidate_registration(self):

        response = self.client.post(
            reverse('candidate_register'),
            {
                'first_name': 'Test',
                'last_name': 'Candidate',
                'username': 'new_candidate',
                'email': 'newcandidate@example.com',
                'password1': 'StrongTest@456',
                'password2': 'StrongTest@456'
            }
        )

        self.assertRedirects(
            response,
            reverse('login')
        )

        user = User.objects.get(
            username='new_candidate'
        )

        self.assertEqual(user.role, 'candidate')

        self.assertTrue(
            user.check_password('StrongTest@456')
        )

    def test_recruiter_registration(self):

        response = self.client.post(
            reverse('recruiter_register'),
            {
                'first_name': 'Test',
                'last_name': 'Recruiter',
                'username': 'new_recruiter',
                'email': 'newrecruiter@example.com',
                'password1': 'StrongTest@456',
                'password2': 'StrongTest@456'
            }
        )

        self.assertRedirects(
            response,
            reverse('login')
        )

        user = User.objects.get(
            username='new_recruiter'
        )

        self.assertEqual(user.role, 'recruiter')

    def test_candidate_login(self):

        response = self.client.post(
            reverse('login'),
            {
                'username': 'candidate_test',
                'password': 'TestPassword@123'
            },
            follow=True
        )

        self.assertRedirects(
            response,
            reverse('candidate_dashboard'),
            status_code=302
        ) if len(response.redirect_chain) == 1 else None

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.redirect_chain[-1][0],
            reverse('candidate_dashboard')
        )

    def test_candidate_dashboard(self):

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('candidate_dashboard')
        )

        self.assertEqual(response.status_code, 200)

    def test_recruiter_dashboard(self):

        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse('recruiter_dashboard')
        )

        self.assertEqual(response.status_code, 200)

    def test_candidate_cannot_access_recruiter(self):

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('recruiter_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_recruiter_cannot_access_candidate(self):

        self.client.force_login(self.recruiter)

        response = self.client.get(
            reverse('candidate_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_dashboard_requires_login(self):

        response = self.client.get(
            reverse('candidate_dashboard')
        )

        self.assertEqual(response.status_code, 302)

    def test_logout(self):

        self.client.force_login(self.candidate)

        response = self.client.post(
            reverse('logout')
        )

        self.assertRedirects(
            response,
            reverse('home')
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )
