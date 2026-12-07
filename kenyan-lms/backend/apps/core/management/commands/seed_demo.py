"""Create a small, clearly labelled demonstration dataset for exploration.

Run from backend/:  python manage.py seed_demo
Safe to run once. If the demonstration institution already exists it does nothing.
This only ADDS data; it never deletes or resets anything.

All learning material below comes from the KLB Elimu content blueprint. It is
original demonstration content, not an official KLB publication or an approved
curriculum resource. No ISBN, price, KLB title or school partnership is invented.
"""
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.academics.models import SchoolEvent
from apps.analytics.models import AnalyticsSnapshot
from apps.accounts.models import OnboardingProfile
from apps.assessments.models import Exam, ExamResult, Question, Quiz, QuizQuestion
from apps.attendance.models import AttendanceRecord
from apps.communications.models import Announcement, Notification
from apps.content.models import Chapter, ContentAccess, DigitalTextbook, Exercise, Publisher
from apps.core.constants import Roles
from apps.courses.models import Assignment, Course, Lesson, Module, Submission
from apps.curriculum.models import (
    Competency, CurriculumFramework, EducationLevel, LearningArea,
    LearningOutcome, Rubric, RubricLevel, Strand, SubStrand,
)
from apps.guardians.models import Guardian
from apps.institutions.models import AcademicYear, Institution, InstitutionType, SchoolClass, Subject, Term
from apps.learners.models import Learner, LearnerGuardian
from apps.reports.models import ReportSnapshot
from apps.teachers.models import LessonPlan, Teacher, TeacherApproval, TeacherClassAssignment

User = get_user_model()
DEMO_CODE = "DEMO01"
DEMO_MARKER = "Demonstration record."

COURSE_TITLE = "Mathematics Foundations – Working with Fractions"
COURSE_DESCRIPTION = (
    "Fractions are part of everyday life. We use them when sharing food, measuring "
    "ingredients, dividing objects and comparing quantities.\n"
    "In this learning unit, you will explore what fractions mean, how they are "
    "represented and how to work with simple examples."
)
LEARNING_OBJECTIVES = [
    "Explain a fraction as part of a whole.",
    "Identify the numerator and denominator.",
    "Recognise common fractions.",
    "Represent simple fractions using objects or diagrams.",
    "Solve basic fraction problems.",
]
LESSON_ONE = """Imagine sharing a cake equally between four friends.
Each friend receives one of four equal pieces. That piece represents one-quarter of the whole cake.
This is the idea behind a fraction: showing how much of a whole we have.

Understanding the parts
Consider the fraction 3/4.
The numerator is 3. It tells us how many parts we are considering.
The denominator is 4. It tells us how many equal parts make up the whole.

Worked example
A chocolate bar is divided into 8 equal pieces. A learner eats 3 pieces.
The fraction eaten is 3/8.
The fraction remaining is 5/8.

Think about it:
Why must the pieces be equal when representing a fraction of a whole?

Class activity:
Draw a rectangle and divide it into four equal parts. Shade one part.
Write the fraction represented by the shaded section.

Knowledge check:
In the fraction 2/5, what is the numerator?
What does the denominator tell us?
A fruit is divided into six equal pieces and two are eaten. What fraction was eaten?
What fraction remains?

Suggested answers:
2.
The total number of equal parts in the whole.
2/6.
4/6.

Lesson conclusion:
A fraction helps us describe a part of something. Remember to identify the whole, check that its parts are equal and then count the parts being considered.
Next lesson: Comparing Simple Fractions."""
LESSON_TWO = """Which is greater: one-half or one-quarter?
Imagine two identical cakes. Divide one into two equal pieces and the other into four equal pieces.
One-half represents a larger piece than one-quarter because the original whole is the same size.

Remember:
When comparing fractions, pay attention to the size of the whole and how many equal parts it has been divided into.

Practice activity:
Arrange these fractions from smallest to largest:
1/4, 1/2, 1/3.
Suggested answer:
1/4, 1/3, 1/2.

Reflection:
Explain why the size of a whole matters when comparing fractions."""
LESSON_THREE = """Fractions are not only found in Mathematics books. We use them when sharing, measuring, cooking, shopping and describing quantities.

Examples:
Half a litre of milk.
A quarter of an hour.
Three-quarters of a metre.
Half of a classroom activity completed.

Activity:
Find three examples of fractions you can observe at home or school. Write each example and explain what the fraction represents.

Lesson conclusion:
Mathematics becomes easier to understand when we connect ideas to the things we see and do every day."""
ASSIGNMENT_TITLE = "Fractions Around Us"
ASSIGNMENT_INSTRUCTIONS = """Look around your home or school and identify three situations where fractions are used.
For each example:
Describe the object or situation.
Write the fraction involved.
Explain what the numerator represents.
Explain what the denominator represents.
Present your work in writing or using labelled drawings.
Submission type: Written response or image attachment.
Suggested assessment criteria:
Criteria
Marks
Identifies three relevant examples
3
Correctly represents the fractions
3
Explains numerator and denominator
2
Clarity and completeness
2
Total
10
This marking scheme is illustrative and should be editable by the teacher."""
QUIZ_TITLE = "A Quick Check on Fractions"
QUIZ_DESCRIPTION = "Answer each question carefully. Select the best answer or provide a short response where requested."
RESOURCE_TITLE = "Exploring Mathematics: Practice and Discovery"
RESOURCE_DESCRIPTION = """A practice resource designed to help learners revisit mathematical concepts, work through examples and build confidence through guided exercises.
What you will find inside:
Worked examples.
Practice questions.
Topic summaries.
Guided activities.
Access label: Demonstration resource – not a published KLB title.
This example is for interface demonstration only. It must not be presented as an actual KLB publication or used to imply a real ISBN or publishing record."""
TEACHER_RESOURCE_TITLE = "A Guide to Preparing a Meaningful Lesson"
TEACHER_RESOURCE_INTRO = (
    "A good lesson gives learners something to think about, something to practise "
    "and an opportunity to demonstrate what they have understood."
)
TEACHER_RESOURCE_CONTENT = """A good lesson gives learners something to think about, something to practise and an opportunity to demonstrate what they have understood.

Suggested preparation checklist:
Confirm the learning objectives.
Review the relevant curriculum material.
Prepare the learning resources.
Identify questions to introduce the topic.
Plan an activity that involves learners.
Prepare a way to check understanding.
Consider learners who may need additional support.

The best lessons do more than cover a topic. They give learners a reason to engage with it."""
OTHER_COURSE_CARDS = [
    (
        "English Language – Reading for Understanding", "English", "Languages",
        "Explore short reading passages, identify key ideas, develop vocabulary and practise answering questions about what you have read.",
    ),
    (
        "Science – Discovering the World Around Us", "Science", "Science",
        "Explore familiar natural and physical phenomena through observation, questions and simple learning activities.",
    ),
    (
        "Social Studies – Understanding Our Communities", "Social Studies", "Humanities",
        "Explore how people, places and communities connect, and learn how our surroundings influence everyday life.",
    ),
    (
        "English Language – Writing with Purpose", "English", "Languages",
        "Practise organising ideas, constructing clear sentences and communicating information through writing.",
    ),
    (
        "Digital Literacy – Using Technology Responsibly", "Digital Literacy", "Digital Literacy",
        "Explore basic digital skills, safe technology use and responsible participation in digital environments.",
    ),
]


class Command(BaseCommand):
    help = "Create demonstration institution, users and blueprint learning material (adds only)."

    @transaction.atomic
    def handle(self, *args, **options):
        if Institution.objects.filter(code=DEMO_CODE).exists():
            self.stdout.write("Demonstration data already present. Nothing changed.")
            return

        primary, _ = InstitutionType.objects.get_or_create(code="PRI", defaults={"name": "Primary School"})
        secondary, _ = InstitutionType.objects.get_or_create(code="SEC", defaults={"name": "Senior School"})

        school = Institution.objects.create(
            name="Mwangaza Demonstration School", code=DEMO_CODE, institution_type=primary,
            county="Nairobi", town="Nairobi", email="office@mwangaza.demo",
        )

        def make_user(username, role, first, last):
            # No password is stored or printed here. Set one locally with
            # `python manage.py changepassword <username>`.
            return User.objects.create_user(
                username=username, password=None, role=role,
                first_name=first, last_name=last, institution=school,
            )

        admin = make_user("demo_admin", Roles.ADMIN, "Asha", "Mwangi")
        teacher_user = make_user("demo_teacher", Roles.TEACHER, "Joseph", "Kamau")
        guardian_user = make_user("demo_guardian", Roles.GUARDIAN, "Grace", "Otieno")
        learner_user = make_user("demo_learner", Roles.LEARNER, "Amina", "Otieno")
        learner_name = learner_user.get_full_name() or learner_user.username

        # Platform superuser (no institution) for exploring platform features.
        platform_user = User.objects.filter(username="platform_admin").first()
        if platform_user is None:
            platform_user = User.objects.create_user(
                username="platform_admin", password=None,
                role=Roles.SUPER_ADMIN, first_name="Platform", last_name="Admin",
                is_staff=True, is_superuser=True,
            )

        # Demonstration accounts open straight into their workspaces. Role-specific
        # approval and link flags are set below once the related records exist.
        for user in (platform_user, admin, teacher_user, guardian_user, learner_user):
            profile, _ = OnboardingProfile.objects.get_or_create(user=user)
            profile.profile_complete = True
            profile.save(update_fields=["profile_complete", "updated_at"])

        year = AcademicYear.objects.create(
            institution=school, name="2026", start_date=date(2026, 1, 5),
            end_date=date(2026, 11, 27), is_current=True,
        )
        term = Term.objects.create(
            institution=school, academic_year=year, name="Term 1", sequence=1,
            start_date=date(2026, 1, 5), end_date=date(2026, 4, 3), is_current=True,
        )

        maths = Subject.objects.create(institution=school, name="Mathematics", code="MAT", learning_area="Mathematics")
        english = Subject.objects.create(institution=school, name="English", code="ENG", learning_area="Languages")
        extra_subjects = {}
        for _title, subject_name, learning_area, _description in OTHER_COURSE_CARDS:
            if subject_name == "English":
                extra_subjects[subject_name] = english
                continue
            extra_subjects[subject_name] = Subject.objects.create(
                institution=school, name=subject_name,
                code={"Science": "SCI", "Social Studies": "SST", "Digital Literacy": "DIG"}[subject_name],
                learning_area=learning_area,
            )

        grade5 = SchoolClass.objects.create(
            institution=school, academic_year=year, name="Grade 5", level="PRIMARY", stream="A",
        )

        teacher = Teacher.objects.create(user=teacher_user, institution=school, staff_number="T001")
        teacher.subjects.add(maths, english)
        TeacherClassAssignment.objects.create(
            teacher=teacher, institution=school, school_class=grade5, subject=maths,
            academic_year=year, term=term, is_class_teacher=True,
        )
        TeacherApproval.objects.create(
            institution=school, teacher=teacher, status="APPROVED",
            notes="Demonstration approval so the teacher workspace is immediately usable.",
            decided_by=admin, decided_at=timezone.now(),
        )
        teacher_profile = OnboardingProfile.objects.get(user=teacher_user)
        teacher_profile.teacher_approved = True
        teacher_profile.classes_assigned = True
        teacher_profile.save(update_fields=["teacher_approved", "classes_assigned", "updated_at"])

        learner = Learner.objects.create(
            user=learner_user, institution=school, admission_number="ADM001",
            class_room=grade5, date_of_birth=date(2016, 5, 12), gender="F",
            date_admitted=date(2026, 1, 5),
        )
        guardian = Guardian.objects.create(user=guardian_user, institution=school, phone="+254700000000")
        LearnerGuardian.objects.create(
            learner=learner, guardian=guardian, relationship="Mother", is_primary=True,
            is_verified=True, can_view_academics=True, can_view_attendance=True,
            can_view_fees=False,
        )
        guardian_profile = OnboardingProfile.objects.get(user=guardian_user)
        guardian_profile.guardian_link_verified = True
        guardian_profile.save(update_fields=["guardian_link_verified", "updated_at"])

        # Attendance for the last five school days.
        today = timezone.now().date()
        attendance = []
        for i in range(5):
            attendance.append(AttendanceRecord.objects.create(
                institution=school, learner=learner, school_class=grade5, term=term,
                date=today - timedelta(days=i),
                status="PRESENT" if i != 2 else "LATE", marked_by=teacher_user,
            ))

        # Illustrative curriculum structure. These are demonstration records, not
        # an approved curriculum document or official KLB learning material.
        framework = CurriculumFramework.objects.create(
            name="Demonstration competency framework", code="DEMO-CBC", version="Illustrative",
            description="Illustrative framework for demonstration. Not an approved curriculum document.",
        )
        level = EducationLevel.objects.create(framework=framework, name="Primary", code="PRI", sequence=1)
        area = LearningArea.objects.create(level=level, name="Mathematics", code="MAT")
        strand = Strand.objects.create(learning_area=area, name="Fractions", code="FRA")
        sub = SubStrand.objects.create(strand=strand, name="Working with fractions", code="FRW")
        outcomes = [
            LearningOutcome.objects.create(
                sub_strand=sub, code=f"DEMO.MAT.5.F{index}",
                description=objective,
            )
            for index, objective in enumerate(LEARNING_OBJECTIVES, start=1)
        ]
        Competency.objects.create(
            framework=framework, name="Critical thinking", code="CT",
        )
        rubric = Rubric.objects.create(name="Illustrative CBE achievement scale")
        for i, (name, lo, hi) in enumerate([
            ("Beginning", 0, 39), ("Developing", 40, 59),
            ("Achieving", 60, 79), ("Extending", 80, 100),
        ], start=1):
            RubricLevel.objects.create(rubric=rubric, name=name, min_score=lo, max_score=hi, sequence=i)

        # Exact blueprint learning unit with its three lessons.
        course = Course.objects.create(
            institution=school, title=COURSE_TITLE, code="DEMO-MAT-FRACTIONS",
            subject=maths, teacher=teacher, academic_year=year, term=term,
            education_level=level, status="PUBLISHED", description=COURSE_DESCRIPTION,
        )
        module = Module.objects.create(
            institution=school, course=course, title="Working with Fractions", sequence=1,
        )
        lesson_one = Lesson.objects.create(
            institution=school, module=module, title="What is a fraction?",
            content=LESSON_ONE, learning_outcome=outcomes[0],
            estimated_minutes=25, sequence=1, is_downloadable=True,
        )
        Lesson.objects.create(
            institution=school, module=module, title="Comparing Simple Fractions",
            content=LESSON_TWO, learning_outcome=outcomes[4],
            estimated_minutes=20, sequence=2, is_downloadable=True,
        )
        Lesson.objects.create(
            institution=school, module=module, title="Fractions in Everyday Life",
            content=LESSON_THREE, learning_outcome=outcomes[3],
            estimated_minutes=20, sequence=3, is_downloadable=True,
        )

        assignment = Assignment.objects.create(
            institution=school, course=course, lesson=lesson_one,
            title=ASSIGNMENT_TITLE, instructions=ASSIGNMENT_INSTRUCTIONS,
            due_date=timezone.now() + timedelta(days=7),
            max_score=Decimal("10"), created_by=teacher_user,
            rubric=rubric, is_published=True,
        )
        Submission.objects.create(
            institution=school, assignment=assignment, learner=learner,
            status="SUBMITTED",
        )

        # Exact blueprint quiz, including the short and extended responses.
        quiz = Quiz.objects.create(
            institution=school, title=QUIZ_TITLE, description=QUIZ_DESCRIPTION,
            subject=maths, course=course, is_published=True,
        )
        quiz_questions = [
            (
                "MCQ", "In the fraction 3/5, which number is the denominator?",
                ["3", "5", "8", "2"], "5",
            ),
            (
                "MCQ", "A cake is divided into four equal pieces. One piece is eaten. What fraction remains?",
                ["1/4", "2/4", "3/4", "4/4"], "3/4",
            ),
            (
                "MCQ", "What does the numerator tell us?",
                [
                    "The total number of equal parts.",
                    "The number of parts being considered.",
                    "The size of the whole.",
                    "The number of learners in a class.",
                ],
                "The number of parts being considered.",
            ),
            (
                "SHORT", "Write a fraction to represent two shaded parts out of six equal parts.",
                [], "2/6",
            ),
            (
                "ESSAY", "Explain why the parts of a whole should be equal when representing a fraction.",
                [], "Equal parts ensure that each part represents the same amount of the whole.",
            ),
        ]
        for sequence, (kind, text, options, answer) in enumerate(quiz_questions, start=1):
            question = Question.objects.create(
                institution=school, subject=maths, learning_outcome=outcomes[0],
                question_type=kind, text=text, options=options,
                correct_answer=answer, marks=Decimal("1"), created_by=teacher_user,
            )
            QuizQuestion.objects.create(
                quiz=quiz, question=question, sequence=sequence, marks=Decimal("1"),
            )

        # One real assessment record behind the demonstration parent report.
        exam = Exam.objects.create(
            institution=school, title="Demonstration Mathematics Assessment", subject=maths,
            school_class=grade5, term=term, academic_year=year,
            exam_date=date(2026, 3, 20), max_score=Decimal("100"),
        )
        result = ExamResult.objects.create(
            institution=school, exam=exam, learner=learner,
            score=Decimal("78"), grade="B", recorded_by=teacher_user,
        )

        # Exact demonstration resource. It has no ISBN and is explicitly marked.
        publisher = Publisher.objects.create(
            name="Demonstration resource provider", code="DEMO-RES",
        )
        book = DigitalTextbook.objects.create(
            publisher=publisher, title=RESOURCE_TITLE,
            # The model fills a blank ISBN with an internal catalogue code. A
            # real-looking code must never appear as a publishing record.
            isbn="N/A – demonstration resource",
            subject=maths, education_level=level, curriculum_framework=framework,
            status="PUBLISHED", description=RESOURCE_DESCRIPTION,
            published_at=timezone.now(), license_type="INSTITUTION",
        )
        chapter = Chapter.objects.create(
            textbook=book, title="Fractions", chapter_number=1,
            content=COURSE_DESCRIPTION, learning_outcome=outcomes[0], sequence=1,
        )
        Exercise.objects.create(
            chapter=chapter, title="Fractions practice",
            instructions=QUIZ_DESCRIPTION,
            questions=[
                {"id": 1, "text": "In the fraction 2/5, what is the numerator?", "answer": "2"},
                {"id": 2, "text": "A fruit is divided into six equal pieces and two are eaten. What fraction was eaten?", "answer": "2/6"},
            ],
            max_score=Decimal("10"),
        )
        ContentAccess.objects.create(institution=school, textbook=book, is_active=True)

        # Exact teacher resource, stored as an editable, approved lesson plan.
        LessonPlan.objects.create(
            institution=school, teacher=teacher, school_class=grade5, subject=maths,
            title=TEACHER_RESOURCE_TITLE, objectives=TEACHER_RESOURCE_INTRO,
            content=TEACHER_RESOURCE_CONTENT, status="APPROVED",
        )

        # Draft catalogue cards. The blueprint says these need approval before
        # publication, so they are deliberately not marked PUBLISHED.
        for index, (title, subject_name, _area, description) in enumerate(OTHER_COURSE_CARDS, start=1):
            Course.objects.create(
                institution=school, title=title, code=f"DEMO-{index:02d}",
                subject=extra_subjects[subject_name], teacher=teacher,
                academic_year=year, term=term, status="DRAFT",
                description=description,
            )

        Announcement.objects.create(
            institution=school, title="New learner registered",
            body=(
                "A new learner has been added to your school records. Review the "
                "learner's profile to confirm that the class placement and contact "
                f"details are correct.\n\n{DEMO_MARKER}"
            ),
            published_by=admin, published_at=timezone.now(),
            is_published=True, pinned=True,
        )
        SchoolEvent.objects.create(
            institution=school, title="Demonstration school activity", event_type="MEETING",
            start_datetime=timezone.now() + timedelta(days=7), is_published=True,
        )

        def notify(user, title, body, kind, link):
            Notification.objects.create(
                recipient=user, title=title, body=f"{body}\n\n{DEMO_MARKER}",
                notification_type=kind, link=link,
            )

        notify(
            admin, "New learner registered",
            "A new learner has been added to your school records. Review the learner's profile to confirm that the class placement and contact details are correct.",
            "GENERAL", "/admin/learners",
        )
        notify(
            teacher_user, "Assignment submission received",
            f'{learner_name} has submitted the assignment "{ASSIGNMENT_TITLE}". It is now available for review.',
            "ACADEMIC", "/teacher/assignments",
        )
        notify(
            learner_user, "New lesson published",
            "Your teacher has added a new lesson to Mathematics. Open it and see what you will explore next.",
            "ACADEMIC", "/learner/courses",
        )
        notify(
            learner_user, "New assignment",
            "There is a new assignment waiting for you in Mathematics. Read the instructions and check the submission date.",
            "ACADEMIC", "/learner/assignments",
        )
        notify(
            guardian_user, "New academic report",
            f"A new academic report for {learner_name} is available.",
            "ACADEMIC", "/parent/reports",
        )

        # Reports are generated from the records above, not from invented totals.
        present = sum(1 for record in attendance if record.status == "PRESENT")
        late = sum(1 for record in attendance if record.status == "LATE")
        report_data = {
            "is_demonstration": True,
            "learner": learner_name,
            "period": f"{year.name} {term.name}",
            "assessment": {
                "title": exam.title,
                "score": str(result.score),
                "grade": result.grade,
            },
            "attendance": {"present": present, "late": late},
            "assignment": {"title": assignment.title, "status": "SUBMITTED"},
            "note": "Demonstration report generated from demonstration records.",
        }
        ReportSnapshot.objects.create(
            institution=school, title="Individual Learner Progress",
            report_type="LEARNER", period_label=f"{year.name} {term.name}",
            data=report_data, generated_by=admin,
        )
        AnalyticsSnapshot.objects.create(
            institution=school, dataset=AnalyticsSnapshot.ASSESSMENTS,
            period=f"{year.name}-{term.name}".replace(" ", "-"),
            payload={
                "is_demonstration": True,
                "assessment_titles": [exam.title, quiz.title],
                "note": "Demonstration analytics generated from demonstration records.",
            },
            generated_by=admin, generated_at=timezone.now(),
        )

        self.stdout.write(self.style.SUCCESS("Demonstration data created."))
        self.stdout.write("Demonstration usernames:")
        self.stdout.write("  demo_admin     - school administrator")
        self.stdout.write("  demo_teacher   - teacher")
        self.stdout.write("  demo_learner   - learner")
        self.stdout.write("  demo_guardian  - guardian")
        self.stdout.write("  platform_admin - platform superuser")
        self.stdout.write(
            "Passwords are not set or printed. Set one locally with: "
            "python manage.py changepassword <username>"
        )
