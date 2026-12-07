"""End-to-end evidence for the five-account school workflow.

The workflow deliberately uses the real API for every step that the API
exposes. Two bootstrap details have no neutral API path and are named
explicitly in the test method that covers them:

* the KLB platform administrator account is created with the project's
  ``create_superuser`` model manager (there is no public/API signup for it);
* administrator-created learner and teacher accounts start with an unusable
  password, so the test gives each one a random password with
  ``User.set_password`` only so that the separate sign-in step can be exercised
  without writing a username into the password-reset audit trail.

Lesson publication is likewise represented by the published status of its
course: lessons themselves have no publish field or publish action.
"""
import secrets
from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.accounts.models import User
from apps.core.constants import AttendanceStatus, ContentStatus, Roles
from apps.courses.models import LessonProgress, Submission
from apps.institutions.models import Institution, InstitutionType
from apps.learners.models import LearnerGuardian


@override_settings(DEFAULT_THROTTLE_RATES={
    "auth_login": None,
    "auth_register": None,
    "auth_reset": None,
})
class CompleteFiveAccountWorkflowTests(APITestCase):
    """KLB admin, school admin, teacher, learner and parent in one school."""

    maxDiff = None

    @staticmethod
    def _rows(response):
        data = response.data
        if isinstance(data, dict) and "results" in data:
            return data["results"]
        return data

    @staticmethod
    def _password():
        # Random, long and unlike any of the temporary usernames/names used.
        return f"Wf!{secrets.token_urlsafe(18)}9A"

    def _sign_in(self, client, username, password):
        response = client.post(
            reverse("login"),
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["user"]["username"], username)
        return response

    def _build_workflow(self):
        """Create the five accounts and the real records they work through."""
        token = uuid4().hex
        prefix = f"wf_{token[:12]}"
        school_code = f"WF{token[:6].upper()}"
        today = timezone.localdate()
        passwords = {}

        # The supplied Mathematics demonstration wording is read from the
        # public site-content API, not copied into this test.
        site_response = APIClient().get(reverse("site-content"))
        self.assertEqual(site_response.status_code, status.HTTP_200_OK)
        demo = site_response.data["appPages"]["demo"]
        demo_unit = demo["unit"]
        demo_lesson = demo_unit["lessons"][0]
        demo_assignment = demo["assignment"]
        criteria = demo_assignment["criteria"]
        assignment_max = sum(
            (Decimal(str(item["marks"])) for item in criteria), Decimal("0")
        )

        usernames = {
            "klb": f"{prefix}_klb",
            "school_admin": f"{prefix}_schooladmin",
            "teacher": f"{prefix}_teacher",
            "learner": f"{prefix}_learner",
            "guardian": f"{prefix}_guardian",
        }
        emails = {
            role: f"{username}@example.invalid"
            for role, username in usernames.items()
        }

        # 1. KLB platform administrator: created with the project manager, the
        # only available path for this platform role.
        passwords["klb"] = self._password()
        User.objects.create_superuser(
            username=usernames["klb"],
            email=emails["klb"],
            password=passwords["klb"],
            first_name="Workflow",
            last_name="PlatformAdmin",
        )
        klb = APIClient()
        self._sign_in(klb, usernames["klb"], passwords["klb"])

        # Register and activate the school through the institution API. There
        # is no separate school-approval model or endpoint; is_active is the
        # platform-controlled activation flag.
        kind_response = klb.post(
            reverse("institutiontype-list"),
            {"name": f"Workflow Primary {token}", "code": f"WP{token[:6].upper()}"},
            format="json",
        )
        self.assertEqual(kind_response.status_code, status.HTTP_201_CREATED, kind_response.data)
        school_response = klb.post(
            reverse("institution-list"),
            {
                "name": f"Workflow School {token}",
                "code": school_code,
                "institution_type": kind_response.data["id"],
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(school_response.status_code, status.HTTP_201_CREATED, school_response.data)
        self.assertTrue(school_response.data["is_active"])
        school_id = school_response.data["id"]

        # Create and accept a single-use administrator invitation so the school
        # admin account is genuinely created by the KLB administrator.
        invitation_response = klb.post(
            reverse("admin-invitation-list"),
            {"email": emails["school_admin"], "role": Roles.ADMIN, "institution": school_id},
            format="json",
        )
        self.assertEqual(
            invitation_response.status_code, status.HTTP_201_CREATED, invitation_response.data
        )
        passwords["school_admin"] = self._password()
        accept_client = APIClient()
        accept_response = accept_client.post(
            reverse("admin-invitation-accept"),
            {
                "token": invitation_response.data["token"],
                "username": usernames["school_admin"],
                "email": emails["school_admin"],
                "first_name": "Workflow",
                "last_name": "SchoolAdmin",
                "password": passwords["school_admin"],
            },
            format="json",
        )
        self.assertEqual(accept_response.status_code, status.HTTP_201_CREATED, accept_response.data)
        self.assertEqual(accept_response.data["user"]["role"], Roles.ADMIN)
        accept_client.post(reverse("logout"))

        school = APIClient()
        self._sign_in(school, usernames["school_admin"], passwords["school_admin"])
        me = school.get(reverse("me"))
        self.assertEqual(me.data["role"], Roles.ADMIN)
        self.assertEqual(me.data["institution"], school_id)

        # Academic structure for the class/stream and the Mathematics area.
        year_response = school.post(
            reverse("academicyear-list"),
            {
                "institution": school_id,
                "name": f"Workflow Year {token}",
                "start_date": today.replace(month=1, day=1).isoformat(),
                "end_date": today.replace(month=12, day=31).isoformat(),
                "is_current": True,
            },
            format="json",
        )
        self.assertEqual(year_response.status_code, status.HTTP_201_CREATED, year_response.data)
        year_id = year_response.data["id"]

        term_response = school.post(
            reverse("term-list"),
            {
                "institution": school_id,
                "academic_year": year_id,
                "name": f"Workflow Term {token}",
                "sequence": 1,
                "start_date": today.isoformat(),
                "end_date": (today + timedelta(days=30)).isoformat(),
                "is_current": True,
            },
            format="json",
        )
        self.assertEqual(term_response.status_code, status.HTTP_201_CREATED, term_response.data)
        term_id = term_response.data["id"]

        class_response = school.post(
            reverse("schoolclass-list"),
            {
                "institution": school_id,
                "academic_year": year_id,
                "name": demo_unit["grade"],
                "stream": f"WF{token[:4].upper()}",
                "level": demo_unit["level"],
            },
            format="json",
        )
        self.assertEqual(class_response.status_code, status.HTTP_201_CREATED, class_response.data)
        class_id = class_response.data["id"]
        stream = class_response.data["stream"]

        subject_response = school.post(
            reverse("subject-list"),
            {
                "institution": school_id,
                "name": demo_unit["area"],
                "code": f"AREA{token[:6].upper()}",
                "learning_area": demo_unit["area"],
            },
            format="json",
        )
        self.assertEqual(subject_response.status_code, status.HTTP_201_CREATED, subject_response.data)
        subject_id = subject_response.data["id"]

        # 2. School admin registers the learner directly into that class/stream.
        admission_number = f"ADM-{school_code}-{token[:8].upper()}"
        learner_response = school.post(
            reverse("learner-list"),
            {
                "username": usernames["learner"],
                "first_name": "Workflow",
                "last_name": "Learner",
                "email": emails["learner"],
                "admission_number": admission_number,
                "class_room": class_id,
                "date_of_birth": today.replace(year=today.year - 10).isoformat(),
                "gender": "OTHER",
            },
            format="json",
        )
        self.assertEqual(learner_response.status_code, status.HTTP_201_CREATED, learner_response.data)
        learner_id = learner_response.data["id"]
        self.assertEqual(learner_response.data["class_room"], class_id)
        self.assertIn(stream, learner_response.data["class_name"])

        # Password bootstrap for the API-created learner (see module docstring).
        passwords["learner"] = self._password()
        learner_user = User.objects.get(username=usernames["learner"])
        learner_user.set_password(passwords["learner"])
        learner_user.save(update_fields=["password"])

        # Parent/guardian signs up with the learner number, then the school
        # admin verifies the pending link through the real verification API.
        passwords["guardian"] = self._password()
        guardian_response = APIClient().post(
            reverse("register"),
            {
                "username": usernames["guardian"],
                "email": emails["guardian"],
                "password": passwords["guardian"],
                "first_name": "Workflow",
                "last_name": "Guardian",
                "role": Roles.GUARDIAN,
                "institution": school_id,
                "relationship_to_learner": "Parent",
                "learner_identifier": admission_number,
            },
            format="json",
        )
        self.assertEqual(
            guardian_response.status_code, status.HTTP_201_CREATED, guardian_response.data
        )
        pending = [
            row for row in self._rows(school.get(
                reverse("guardianlinkrequest-list"), {"status": "PENDING"}
            ))
            if row["learner"] == learner_id
        ]
        self.assertEqual(len(pending), 1, pending)
        guardian_profile_id = pending[0]["guardian"]
        verify_response = school.post(
            reverse("guardianlinkrequest-verify", args=[pending[0]["id"]]),
            {
                "is_primary": True,
                "can_view_academics": True,
                "can_view_attendance": True,
            },
            format="json",
        )
        self.assertEqual(verify_response.status_code, status.HTTP_200_OK, verify_response.data)
        self.assertEqual(verify_response.data["status"], "VERIFIED")
        links_response = school.get(reverse("learner-guardians", args=[learner_id]))
        self.assertEqual(links_response.status_code, status.HTTP_200_OK, links_response.data)
        self.assertTrue(
            any(
                link["guardian"] == guardian_profile_id
                and link["is_verified"]
                for link in links_response.data
            ),
            links_response.data,
        )

        # 3. School admin assigns the teacher to the class and learning area.
        teacher_response = school.post(
            reverse("teacher-list"),
            {
                "username": usernames["teacher"],
                "first_name": "Workflow",
                "last_name": "Teacher",
                "email": emails["teacher"],
                "staff_number": f"ST{token[:8].upper()}",
            },
            format="json",
        )
        self.assertEqual(teacher_response.status_code, status.HTTP_201_CREATED, teacher_response.data)
        teacher_id = teacher_response.data["id"]

        # Password bootstrap for the API-created teacher (see module docstring).
        passwords["teacher"] = self._password()
        teacher_user = User.objects.get(username=usernames["teacher"])
        teacher_user.set_password(passwords["teacher"])
        teacher_user.save(update_fields=["password"])

        assignment_response = school.post(
            reverse("teacherassignment-list"),
            {
                "institution": school_id,
                "teacher": teacher_id,
                "school_class": class_id,
                "subject": subject_id,
                "academic_year": year_id,
                "term": term_id,
                "is_class_teacher": True,
            },
            format="json",
        )
        self.assertEqual(
            assignment_response.status_code, status.HTTP_201_CREATED, assignment_response.data
        )
        self.assertEqual(assignment_response.data["school_class"], class_id)
        subject_detail = school.get(reverse("subject-detail", args=[subject_id]))
        self.assertEqual(subject_detail.data["learning_area"], demo_unit["area"])

        teacher = APIClient()
        self._sign_in(teacher, usernames["teacher"], passwords["teacher"])

        # 4. Teacher publishes the demonstration lesson and assignment. There
        # is no lesson publish API, so publication is recorded on the course.
        course_response = teacher.post(
            reverse("course-list"),
            {
                "title": demo_unit["title"],
                "code": f"CRS{token[:6].upper()}",
                "description": demo_unit["intro"],
                "subject": subject_id,
                "teacher": teacher_id,
                "academic_year": year_id,
                "term": term_id,
                "status": ContentStatus.DRAFT,
            },
            format="json",
        )
        self.assertEqual(course_response.status_code, status.HTTP_201_CREATED, course_response.data)
        course_id = course_response.data["id"]
        publish_response = teacher.patch(
            reverse("course-detail", args=[course_id]),
            {"status": ContentStatus.PUBLISHED},
            format="json",
        )
        self.assertEqual(publish_response.status_code, status.HTTP_200_OK, publish_response.data)
        self.assertEqual(publish_response.data["status"], ContentStatus.PUBLISHED)

        module_response = teacher.post(
            reverse("module-list"),
            {
                "institution": school_id,
                "course": course_id,
                "title": demo_unit["title"],
                "sequence": 1,
            },
            format="json",
        )
        self.assertEqual(module_response.status_code, status.HTTP_201_CREATED, module_response.data)
        module_id = module_response.data["id"]

        lesson_content = "\n\n".join(
            str(demo_lesson[key]).strip()
            for key in ("intro", "parts", "example", "activity", "conclusion")
            if demo_lesson.get(key)
        )
        lesson_response = teacher.post(
            reverse("lesson-list"),
            {
                "institution": school_id,
                "module": module_id,
                "title": demo_lesson["title"],
                "content": lesson_content,
                "content_type": "TEXT",
                "sequence": 1,
            },
            format="json",
        )
        self.assertEqual(lesson_response.status_code, status.HTTP_201_CREATED, lesson_response.data)
        lesson_id = lesson_response.data["id"]

        assignment_payload = {
            "course": course_id,
            "lesson": lesson_id,
            "title": demo_assignment["title"],
            "instructions": demo_assignment["instructions"],
            "max_score": str(assignment_max),
            "is_published": True,
        }
        assignment_out = teacher.post(
            reverse("assignment-list"), assignment_payload, format="json"
        )
        self.assertEqual(
            assignment_out.status_code, status.HTTP_201_CREATED, assignment_out.data
        )
        self.assertTrue(assignment_out.data["is_published"])
        assignment_id = assignment_out.data["id"]

        # Attendance is recorded by the school so the parent has real data to
        # read later; no statistics are invented in the test.
        attendance_response = school.post(
            reverse("attendancerecord-list"),
            {
                "learner": learner_id,
                "school_class": class_id,
                "term": term_id,
                "date": today.isoformat(),
                "status": AttendanceStatus.PRESENT,
            },
            format="json",
        )
        self.assertEqual(
            attendance_response.status_code, status.HTTP_201_CREATED, attendance_response.data
        )

        # 5. Learner signs in on a separate client, opens the lesson and submits.
        learner = APIClient()
        self._sign_in(learner, usernames["learner"], passwords["learner"])
        lesson_read = learner.get(reverse("lesson-detail", args=[lesson_id]))
        self.assertEqual(lesson_read.status_code, status.HTTP_200_OK, lesson_read.data)
        self.assertEqual(lesson_read.data["title"], demo_lesson["title"])
        self.assertEqual(lesson_read.data["content"], lesson_content)

        progress_response = learner.post(
            reverse("lessonprogress-mark-complete"), {"lesson": lesson_id}, format="json"
        )
        self.assertIn(
            progress_response.status_code, (status.HTTP_200_OK, status.HTTP_201_CREATED)
        )
        self.assertEqual(progress_response.data["status"], "COMPLETED")
        progress = LessonProgress.objects.get(learner_id=learner_id, lesson_id=lesson_id)
        self.assertEqual(progress.status, "COMPLETED")

        answer = "\n".join(str(item["criterion"]) for item in criteria)
        submission_response = learner.post(
            reverse("submission-list"),
            {"assignment": assignment_id, "text_answer": answer, "status": "SUBMITTED"},
            format="json",
        )
        self.assertEqual(
            submission_response.status_code, status.HTTP_201_CREATED, submission_response.data
        )
        submission_id = submission_response.data["id"]
        stored = Submission.objects.get(pk=submission_id)
        self.assertEqual(stored.learner_id, learner_id)
        self.assertEqual(stored.assignment_id, assignment_id)
        self.assertEqual(stored.text_answer, answer)
        self.assertEqual(stored.status, "SUBMITTED")

        # 6. Teacher marks the stored submission with real feedback.
        feedback = str(demo_assignment.get("note") or "Feedback recorded by the teacher.")
        grade_response = teacher.post(
            reverse("submission-grade", args=[submission_id]),
            {"score": str(assignment_max), "feedback": feedback},
            format="json",
        )
        self.assertEqual(grade_response.status_code, status.HTTP_200_OK, grade_response.data)
        self.assertEqual(grade_response.data["status"], "GRADED")
        self.assertEqual(Decimal(grade_response.data["score"]), assignment_max)
        self.assertEqual(grade_response.data["feedback"], feedback)
        stored.refresh_from_db()
        self.assertEqual(stored.graded_by_id, User.objects.get(username=usernames["teacher"]).pk)
        self.assertIsNotNone(stored.graded_at)

        publish_feedback_response = teacher.post(
            reverse("submission-publish-feedback", args=[submission_id]), {}, format="json"
        )
        self.assertEqual(
            publish_feedback_response.status_code, status.HTTP_200_OK,
            publish_feedback_response.data,
        )
        self.assertEqual(publish_feedback_response.data["status"], "RETURNED")
        self.assertIsNotNone(publish_feedback_response.data["feedback_published_at"])

        # 7. Parent signs in separately and reads linked learner records.
        parent = APIClient()
        self._sign_in(parent, usernames["guardian"], passwords["guardian"])
        report_response = parent.get(
            reverse("learner-report", kwargs={"learner_id": learner_id})
        )
        self.assertEqual(report_response.status_code, status.HTTP_200_OK, report_response.data)
        self.assertEqual(report_response.data["learner"]["id"], learner_id)
        self.assertEqual(report_response.data["learner"]["class"], class_response.data["name"])
        self.assertIn(AttendanceStatus.PRESENT, report_response.data["attendance"])
        self.assertTrue(report_response.data["permissions"]["attendance"])
        self.assertTrue(report_response.data["permissions"]["academics"])

        attendance_read = parent.get(
            reverse("attendancerecord-list"), {"learner": learner_id}
        )
        self.assertEqual(attendance_read.status_code, status.HTTP_200_OK, attendance_read.data)
        attendance_rows = self._rows(attendance_read)
        self.assertEqual(len(attendance_rows), 1, attendance_rows)
        self.assertEqual(attendance_rows[0]["status"], AttendanceStatus.PRESENT)

        picker = parent.get(reverse("report-my-learners"))
        self.assertEqual(picker.status_code, status.HTTP_200_OK, picker.data)
        self.assertIn(learner_id, [row["id"] for row in picker.data])

        submissions_read = parent.get(
            reverse("submission-list"), {"assignment": assignment_id}
        )
        self.assertEqual(submissions_read.status_code, status.HTTP_200_OK, submissions_read.data)
        submission_rows = self._rows(submissions_read)
        self.assertEqual(len(submission_rows), 1, submission_rows)
        self.assertEqual(Decimal(submission_rows[0]["score"]), assignment_max)

        self.assertEqual(
            User.objects.filter(username__startswith=f"{prefix}_").count(), 5
        )

        return {
            "prefix": prefix,
            "usernames": usernames,
            "passwords": passwords,
            "clients": {
                "klb": klb,
                "school": school,
                "teacher": teacher,
                "learner": learner,
                "parent": parent,
            },
            "ids": {
                "school": school_id,
                "class": class_id,
                "learner": learner_id,
                "teacher": teacher_id,
                "lesson": lesson_id,
                "assignment": assignment_id,
                "submission": submission_id,
            },
            "demo": demo,
        }

    def test_workflow_with_direct_super_admin_and_password_bootstrap(self):
        """All workflow stages, including the non-API bootstraps."""
        state = self._build_workflow()
        self.assertEqual(state["demo"]["unit"]["area"], "Mathematics")
        self.assertIsNotNone(LearnerGuardian.objects.filter(
            learner_id=state["ids"]["learner"],
            guardian__user__username=state["usernames"]["guardian"],
            is_verified=True,
        ).first())

    def test_lesson_publication_uses_course_status_no_lesson_publish_api(self):
        """Publication is proven through the course status and published assignment."""
        state = self._build_workflow()
        course_id = self._rows(state["clients"]["teacher"].get(reverse("course-list")))[0]["id"]
        course = state["clients"]["learner"].get(reverse("course-detail", args=[course_id]))
        self.assertEqual(course.status_code, status.HTTP_200_OK, course.data)
        self.assertEqual(course.data["status"], ContentStatus.PUBLISHED)
        assignment = state["clients"]["teacher"].get(
            reverse("assignment-detail", args=[state["ids"]["assignment"]])
        )
        self.assertTrue(assignment.data["is_published"])

    def test_role_isolation_across_five_workspaces(self):
        """Allowed workspaces succeed; cross-role and cross-school reads are denied."""
        state = self._build_workflow()
        clients = state["clients"]
        ids = state["ids"]

        other_school_response = clients["klb"].post(
            reverse("institution-list"),
            {
                "name": f"Other Workflow School {state['prefix']}",
                "code": f"OT{state['prefix'][3:9].upper()}",
                "institution_type": self._rows(
                    clients["klb"].get(reverse("institutiontype-list"))
                )[0]["id"],
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(
            other_school_response.status_code, status.HTTP_201_CREATED,
            other_school_response.data,
        )
        other_school_id = other_school_response.data["id"]

        # KLB admin: platform-wide reads, but not a parent-only action.
        self.assertEqual(
            clients["klb"].get(reverse("institution-list")).status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            clients["klb"].get(reverse("institution-detail", args=[ids["school"]])).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["klb"].post(
                reverse("guardianlinkrequest-list"),
                {"learner_identifier": "unused", "relationship": "Parent"},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # School admin: school records yes, platform writes and other schools no.
        self.assertEqual(
            clients["school"].get(reverse("learner-list")).status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            clients["school"].get(
                reverse("learner-detail", args=[ids["learner"]])
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["school"].post(
                reverse("institution-list"),
                {"name": "Denied", "code": "DENIED"},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["school"].get(
                reverse("institution-detail", args=[other_school_id])
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Teacher: teaching workspace yes, people management and other schools no.
        self.assertEqual(
            clients["teacher"].get(reverse("lesson-list")).status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            clients["teacher"].post(
                reverse("learner-list"),
                {"username": f"{state['prefix']}_denied", "first_name": "Denied",
                 "last_name": "Denied"},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["teacher"].get(
                reverse("institution-detail", args=[other_school_id])
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Learner: own lesson and own report yes; staff writes and dashboards no.
        self.assertEqual(
            clients["learner"].get(
                reverse("lesson-detail", args=[ids["lesson"]])
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["learner"].get(
                reverse("learner-report", kwargs={"learner_id": ids["learner"]})
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["learner"].post(
                reverse("lesson-list"), {"module": 1, "title": "Denied"}, format="json"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["learner"].get(reverse("school-dashboard")).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["learner"].get(
                reverse("institution-detail", args=[other_school_id])
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Parent: linked records yes; attendance writes, dashboards and other
        # schools no.
        self.assertEqual(
            clients["parent"].get(
                reverse("learner-detail", args=[ids["learner"]])
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["parent"].get(
                reverse("attendancerecord-list"), {"learner": ids["learner"]}
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            clients["parent"].post(
                reverse("attendancerecord-list"),
                {"learner": ids["learner"], "date": timezone.localdate().isoformat(),
                 "status": AttendanceStatus.PRESENT},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["parent"].get(reverse("school-dashboard")).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            clients["parent"].get(
                reverse("institution-detail", args=[other_school_id])
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
