"""Ownership and retry-safety checks for textbook reading progress."""
from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.content.models import Chapter, ChapterProgress, DigitalTextbook, Publisher
from apps.core.constants import ContentStatus, Roles
from apps.guardians.models import Guardian
from apps.institutions.models import (
    AcademicYear, Institution, InstitutionType, SchoolClass, Subject,
)
from apps.learners.models import Learner, LearnerGuardian

User = get_user_model()
PASSWORD = "StrongPass123!"


class ChapterProgressTests(APITestCase):
    def setUp(self):
        kind = InstitutionType.objects.create(name="Reader Type", code="RDT")
        self.school = Institution.objects.create(
            name="Reader School", code="RDT-A", institution_type=kind,
        )
        year = AcademicYear.objects.create(
            institution=self.school, name="2026", start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
        )
        school_class = SchoolClass.objects.create(
            institution=self.school, academic_year=year, name="Grade 7",
        )
        subject = Subject.objects.create(institution=self.school, name="English")
        publisher = Publisher.objects.create(name="Reader Publisher", code="RDTPUB")
        textbook = DigitalTextbook.objects.create(
            publisher=publisher, title="Reader textbook", subject=subject,
            status=ContentStatus.PUBLISHED, published_at="2026-01-01T00:00:00Z",
        )
        from apps.content.models import ContentAccess

        ContentAccess.objects.create(
            textbook=textbook, institution=self.school, is_active=True,
            licence_reference="TEST-LICENCE",
        )
        self.chapter = Chapter.objects.create(textbook=textbook, title="Opening chapter")
        self.second_chapter = Chapter.objects.create(
            textbook=textbook, title="Second chapter", chapter_number=2,
        )

        learner_user = User.objects.create_user(
            username="reader-learner", password=PASSWORD,
            role=Roles.LEARNER, institution=self.school,
        )
        self.learner = Learner.objects.create(
            user=learner_user, institution=self.school,
            admission_number="RDT-L1", class_room=school_class,
        )
        peer_user = User.objects.create_user(
            username="reader-peer", password=PASSWORD,
            role=Roles.LEARNER, institution=self.school,
        )
        self.peer = Learner.objects.create(
            user=peer_user, institution=self.school,
            admission_number="RDT-L2", class_room=school_class,
        )
        guardian_user = User.objects.create_user(
            username="reader-guardian", password=PASSWORD,
            role=Roles.GUARDIAN, institution=self.school,
        )
        guardian = Guardian.objects.create(
            user=guardian_user, institution=self.school, guardian_number="RDT-G1",
        )
        LearnerGuardian.objects.create(
            learner=self.learner, guardian=guardian, is_verified=True,
            can_view_academics=True,
        )
        self.guardian_user = guardian_user

    def test_mark_is_idempotent_and_cannot_target_another_learner(self):
        self.client.force_authenticate(user=self.learner.user)
        url = reverse("chapterprogress-mark")

        first = self.client.post(url, {
            "chapter": self.chapter.id,
            "learner": self.peer.id,
            "status": "IN_PROGRESS",
        }, format="json")
        self.assertEqual(first.status_code, status.HTTP_200_OK, first.data)
        record = ChapterProgress.objects.get(chapter=self.chapter)
        self.assertEqual(record.learner_id, self.learner.id)

        second = self.client.post(url, {
            "chapter": self.chapter.id,
            "status": "COMPLETED",
        }, format="json")
        self.assertEqual(second.status_code, status.HTTP_200_OK, second.data)
        record.refresh_from_db()
        self.assertEqual(record.status, "COMPLETED")
        self.assertEqual(ChapterProgress.objects.count(), 1)

    def test_guardian_reads_only_the_selected_linked_learner(self):
        own = ChapterProgress.objects.create(
            institution=self.school, learner=self.learner, chapter=self.chapter,
        )
        other = ChapterProgress.objects.create(
            institution=self.school, learner=self.peer, chapter=self.second_chapter,
        )
        self.client.force_authenticate(user=self.guardian_user)
        url = reverse("chapterprogress-list")

        listed = self.client.get(url)
        self.assertEqual([row["id"] for row in listed.data["results"]], [own.id])

        selected = self.client.get(url, {"learner": self.learner.id})
        self.assertEqual([row["id"] for row in selected.data["results"]], [own.id])

        rejected = self.client.get(url, {"learner": self.peer.id})
        self.assertEqual(rejected.data["results"], [])
        self.assertNotIn(other.id, [row["id"] for row in rejected.data["results"]])
