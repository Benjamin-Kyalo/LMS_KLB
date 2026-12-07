"""The demonstration seeder uses the blueprint wording and no invented KLB title."""
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase

from apps.accounts.models import OnboardingProfile
from apps.assessments.models import Question, Quiz
from apps.communications.models import Notification
from apps.content.models import DigitalTextbook, Publisher
from apps.courses.models import Assignment, Course, Lesson
from apps.core.management.commands import seed_demo
from apps.institutions.models import Institution
from apps.reports.models import ReportSnapshot
from apps.teachers.models import LessonPlan


class SeedDemoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_school_is_clearly_labelled_as_demonstration(self):
        school = Institution.objects.get(code=seed_demo.DEMO_CODE)
        self.assertIn("Demonstration", school.name)

    def test_demo_accounts_open_their_workspaces(self):
        for profile in OnboardingProfile.objects.all():
            self.assertTrue(profile.is_complete, profile.user.username)

    def test_fractions_unit_uses_exact_blueprint_material(self):
        course = Course.objects.get(title=seed_demo.COURSE_TITLE)
        self.assertEqual(course.description, seed_demo.COURSE_DESCRIPTION)
        titles = list(Lesson.objects.filter(module__course=course).values_list("title", flat=True))
        self.assertEqual(
            titles,
            ["What is a fraction?", "Comparing Simple Fractions", "Fractions in Everyday Life"],
        )
        content = list(Lesson.objects.filter(module__course=course).values_list("content", flat=True))
        self.assertEqual(
            content,
            [seed_demo.LESSON_ONE, seed_demo.LESSON_TWO, seed_demo.LESSON_THREE],
        )

        assignment = Assignment.objects.get(course=course, title=seed_demo.ASSIGNMENT_TITLE)
        self.assertEqual(assignment.instructions, seed_demo.ASSIGNMENT_INSTRUCTIONS)
        self.assertEqual(assignment.max_score, Decimal("10"))

        quiz = Quiz.objects.get(course=course, title=seed_demo.QUIZ_TITLE)
        self.assertEqual(quiz.description, seed_demo.QUIZ_DESCRIPTION)
        questions = Question.objects.filter(
            quizquestion__quiz=quiz,
        ).order_by("quizquestion__sequence")
        self.assertEqual(questions.count(), 5)
        self.assertEqual(questions[0].text, "In the fraction 3/5, which number is the denominator?")
        self.assertEqual(questions[0].correct_answer, "5")
        self.assertEqual(questions[1].correct_answer, "3/4")
        self.assertEqual(questions[2].correct_answer, "The number of parts being considered.")
        self.assertEqual(questions[3].correct_answer, "2/6")
        self.assertEqual(
            questions[4].correct_answer,
            "Equal parts ensure that each part represents the same amount of the whole.",
        )

    def test_resource_and_teacher_material_have_no_invented_klb_record(self):
        book = DigitalTextbook.objects.get(title=seed_demo.RESOURCE_TITLE)
        self.assertEqual(book.isbn, "N/A – demonstration resource")
        self.assertEqual(book.description, seed_demo.RESOURCE_DESCRIPTION)
        self.assertIn("not a published KLB title", book.description)
        self.assertFalse(Publisher.objects.filter(name__contains="KLB").exists())
        self.assertFalse(DigitalTextbook.objects.filter(isbn="978-000-000-000-0").exists())

        plan = LessonPlan.objects.get(title=seed_demo.TEACHER_RESOURCE_TITLE)
        self.assertEqual(plan.content, seed_demo.TEACHER_RESOURCE_CONTENT)

    def test_notifications_and_reports_are_labelled_demonstrations(self):
        self.assertGreaterEqual(Notification.objects.count(), 5)
        for notification in Notification.objects.all():
            self.assertIn(seed_demo.DEMO_MARKER, notification.body)

        report = ReportSnapshot.objects.get(title="Individual Learner Progress")
        self.assertTrue(report.data["is_demonstration"])
        self.assertEqual(report.data["assessment"]["score"], "78")
