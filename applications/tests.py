
from datetime import timedelta
from io import BytesIO
from tempfile import TemporaryDirectory

from django.test import TransactionTestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from pypdf import PdfWriter

from candidates.models import CandidateProfile
from recruiters.models import Company, RecruiterProfile
from jobs.models import Job
from .models import Application


User = get_user_model()


class JobPortalTests(TransactionTestCase):

    def setUp(self):

        temp = TemporaryDirectory()

        self.addCleanup(temp.cleanup)

        self.enterContext(
            self.settings(MEDIA_ROOT=temp.name)
        )

        self.candidate = User.objects.create_user(
            username='test_candidate',
            email='candidate@example.com',
            password='TestPassword@123',
            role='candidate'
        )

        self.recruiter = User.objects.create_user(
            username='test_recruiter',
            email='recruiter@example.com',
            password='TestPassword@123',
            role='recruiter'
        )

        self.other_recruiter = User.objects.create_user(
            username='other_recruiter',
            email='other@example.com',
            password='TestPassword@123',
            role='recruiter'
        )

        self.candidate_profile = CandidateProfile.objects.create(
            user=self.candidate,
            phone='9000000000',
            education='B.E. CSE',
            skills='Python, Django, MySQL',
            experience=0,
            location='Bengaluru'
        )

        # Create a synthetic PDF for testing

        writer = PdfWriter()

        writer.add_blank_page(
            width=100,
            height=100
        )

        buffer = BytesIO()

        writer.write(buffer)

        self.pdf_bytes = buffer.getvalue()

        self.candidate_profile.resume.save(
            'test_resume.pdf',
            ContentFile(self.pdf_bytes),
            save=True
        )

        self.company = Company.objects.create(
            owner=self.recruiter,
            name='Test Technologies',
            description='Software company',
            location='Bengaluru'
        )

        self.recruiter_profile = RecruiterProfile.objects.create(
            user=self.recruiter,
            company=self.company,
            designation='HR Recruiter',
            phone='9000000001'
        )

        self.job = Job.objects.create(
            recruiter=self.recruiter_profile,
            title='Python Developer',
            description='Develop Python applications',
            required_skills='Python, Django',
            location='Bengaluru',
            job_type=Job.JobType.FULL_TIME,
            experience_required=0,
            deadline=timezone.localdate() + timedelta(days=10)
        )

    def test_job_creation(self):

        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse('create_job'),
            {
                'title': 'Django Developer',
                'description': 'Develop Django applications',
                'required_skills': 'Python, Django',
                'location': 'Bengaluru',
                'job_type': 'full_time',
                'experience_required': 0,
                'salary_min': 300000,
                'salary_max': 500000,
                'deadline': (
                    timezone.localdate() + timedelta(days=10)
                ).isoformat(),
                'is_active': 'on'
            }
        )

        self.assertRedirects(
            response,
            reverse('manage_jobs')
        )

        self.assertTrue(
            Job.objects.filter(
                title='Django Developer'
            ).exists()
        )

    def test_job_search(self):

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('job_list'),
            {'q': 'Python'}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            'Python Developer'
        )

    def test_apply_job(self):

        self.client.force_login(self.candidate)

        response = self.client.post(
            reverse(
                'apply_job',
                args=[self.job.pk]
            )
        )

        self.assertRedirects(
            response,
            reverse('my_applications')
        )

        self.assertTrue(
            Application.objects.filter(
                candidate=self.candidate_profile,
                job=self.job
            ).exists()
        )

    def test_duplicate_application(self):

        self.client.force_login(self.candidate)

        url = reverse(
            'apply_job',
            args=[self.job.pk]
        )

        self.client.post(url)

        self.client.post(url)

        self.assertEqual(
            Application.objects.filter(
                candidate=self.candidate_profile,
                job=self.job
            ).count(),
            1
        )

    def test_cannot_apply_to_closed_job(self):

        self.job.is_active = False
        self.job.save()

        self.client.force_login(self.candidate)

        response = self.client.post(
            reverse(
                'apply_job',
                args=[self.job.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_recruiter_cannot_edit_job(self):

        self.client.force_login(self.other_recruiter)

        response = self.client.get(
            reverse(
                'edit_job',
                args=[self.job.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_update_application_status(self):

        application = Application.objects.create(
            candidate=self.candidate_profile,
            job=self.job
        )

        self.client.force_login(self.recruiter)

        response = self.client.post(
            reverse(
                'update_status',
                args=[application.pk]
            ),
            {'status': 'shortlisted'}
        )

        self.assertRedirects(
            response,
            reverse(
                'job_applicants',
                args=[self.job.pk]
            )
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            'shortlisted'
        )

    def test_other_recruiter_cannot_update_status(self):

        application = Application.objects.create(
            candidate=self.candidate_profile,
            job=self.job
        )

        self.client.force_login(self.other_recruiter)

        response = self.client.post(
            reverse(
                'update_status',
                args=[application.pk]
            ),
            {'status': 'rejected'}
        )

        self.assertEqual(response.status_code, 404)

        application.refresh_from_db()

        self.assertEqual(application.status, 'applied')

    def test_candidate_can_download_resume(self):

        self.client.force_login(self.candidate)

        response = self.client.get(
            reverse('candidate_resume')
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response['Content-Type'],
            'application/pdf'
        )

        response.close()

    def test_other_recruiter_cannot_download_resume(self):

        application = Application.objects.create(
            candidate=self.candidate_profile,
            job=self.job
        )

        self.client.force_login(self.other_recruiter)

        response = self.client.get(
            reverse(
                'applicant_resume',
                args=[application.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_job_with_applications_cannot_be_deleted(self):

        Application.objects.create(
            candidate=self.candidate_profile,
            job=self.job
        )

        self.client.force_login(self.recruiter)

        self.client.post(
            reverse(
                'delete_job',
                args=[self.job.pk]
            )
        )

        self.assertTrue(
            Job.objects.filter(
                pk=self.job.pk
            ).exists()
        )

    def test_invalid_resume_upload(self):

        self.client.force_login(self.candidate)

        invalid_file = SimpleUploadedFile(
            'fake.pdf',
            b'This is not a PDF.',
            content_type='application/pdf'
        )

        response = self.client.post(
            reverse('candidate_profile'),
            {
                'phone': '9000000000',
                'education': 'B.E. CSE',
                'skills': 'Python, Django',
                'experience': 0,
                'location': 'Bengaluru',
                'resume': invalid_file
            }
        )

        self.assertContains(
            response,
            'The uploaded file is not a valid PDF.'
        )

    def test_valid_resume_upload(self):

        self.client.force_login(self.candidate)

        pdf_file = SimpleUploadedFile(
            'new_resume.pdf',
            self.pdf_bytes,
            content_type='application/pdf'
        )

        response = self.client.post(
            reverse('candidate_profile'),
            {
                'phone': '9000000000',
                'education': 'B.E. CSE',
                'skills': 'Python, Django',
                'experience': 0,
                'location': 'Bengaluru',
                'resume': pdf_file
            }
        )

        self.assertRedirects(
            response,
            reverse('candidate_profile')
        )

        self.candidate_profile.refresh_from_db()

        self.assertTrue(
            self.candidate_profile.resume.name.endswith('.pdf')
        )
