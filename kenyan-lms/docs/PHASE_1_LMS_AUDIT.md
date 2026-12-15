# Phase 1 — LMS inspection and overhaul baseline

Date: 14 December 2026
Scope: the complete KLB Elimu application in this repository
Status: inspection complete; baseline test suite partly re-run (backend run in progress at the time of writing)

This document records what exists today, how it behaves, what is worth keeping and what must change before the interface and learning experience are overhauled. It is deliberately factual: every finding below is tied to a route, model, API endpoint or test that exists in the repository.

---

## 1. Method

1. Read the route table, layouts, role utilities and every page entry point.
2. Read the backend URL configuration and the models for learning, content, assessment, curriculum, accounts and analytics.
3. Read the shared components that most admin pages depend on.
4. Ran the frontend suite and the backend suite, and recorded the result.
5. Reviewed the design layer (tokens, global CSS, responsive rules, accessibility conventions).
6. Cross-checked the target requirements in `docs/FUNCTIONAL_REQUIREMENTS.md` and the prior gap analysis in `docs/CURRENT_STATE_AUDIT.md`.
7. Compared the result with the seven reference platforms in Phase 2 (separate document).

No production data, credentials or live services were touched.

---

## 2. Baseline test evidence

| Check | Command | Result |
| --- | --- | --- |
| Frontend suite | `npx vitest run` | 60 test files, 221 tests. First run: 220 passed, 1 failed on a stale pricing heading assertion. Assertion corrected; the affected file now passes 8/8. Full re-run pending after the fix. |
| Backend suite | `manage.py test --noinput` | 320 tests discovered. First attempt failed because a leftover `test_lms` database existed; re-run started with `--noinput`. Result recorded in section 12 when complete. |
| Django checks | `manage.py check` | Clean. |
| Migration drift | `makemigrations --check --dry-run` | "No changes detected". |
| Theming tests | `manage.py test apps.theming` | 40/40 passed (recorded before this audit). |

The existing suites are a real asset. They already cover permissions, tenant scoping, form behaviour, public content parity and the copy migration. The overhaul must keep them green rather than replace them.

---

## 3. What the product is today

- **Backend:** Django 6.1 + Django REST Framework, PostgreSQL, 21 apps, 87 models, about 90 registered API routes.
- **Frontend:** React 19 + Vite 8, React Router 7, 77 page modules, 143 route declarations (including legacy redirects), 35 shared components, 50 test files.
- **Auth:** Django session cookie (HttpOnly) plus CSRF cookie echoed as `X-CSRFToken`; token authentication is also enabled. Roles and capabilities are enforced in the API, with client checks used only to shape the UI.
- **Tenancy:** institution-scoped models and querysets; platform super admins have no institution scope.
- **Content:** managed public content pack with stored overrides, versioned theme palettes, licence-controlled digital textbooks.
- **Design:** token-based palette with fixed semantic colours, one large `global.css`, a smaller `product-refresh.css`, reduced-motion support and a labelled back-to-top control.

### Role map

| Experience | Role values | Portal | Primary shell |
| --- | --- | --- | --- |
| Learner | `LEARNER` | `/portal` | `PortalLayout` |
| Parent / guardian | `GUARDIAN` | `/portal` | `PortalLayout` |
| Teacher | `TEACHER`, custom roles with `admin.access` | `/admin` | `DashboardLayout` |
| School administrator | `ADMIN`, `SUPER_ADMIN` | `/admin` | `DashboardLayout` |
| KLB platform administrator | `SUPER_ADMIN` (platform scope) | `/admin` | `DashboardLayout` (shared) |

There are six built-in roles plus `CUSTOM`. A custom role is a named capability bundle, not a duplicate experience.

**Finding:** the five required experiences exist as permissions, but not as five distinct interfaces. Teacher, school administrator and KLB administrator all receive the same sidebar and the same dashboard composition. Learner and guardian share almost the same flat navigation. This is the central interface problem the overhaul must solve.

---

## 4. Route and page inventory

Routes are grouped by the experience that actually uses them. Legacy top-level redirects are excluded from the verdicts.

### 4.1 Public discovery

| Route(s) | Page | Verdict |
| --- | --- | --- |
| `/`, `/home` | `Home` | Retain structure, simplify sections and reduce decorative density. |
| `/for-schools`, `/for-teachers`, `/for-learners`, `/for-parents`, `/about`, `/help`, `/contact`, `/faq`, `/pricing`, `/privacy`, `/terms`, `/acceptable-use`, `/accessibility-statement` | `PublicPage` generic renderer | Retain the managed-content approach. Improve typography, section rhythm and navigation consistency. |
| `/library` | `Library` + `PublicBookShelf` + `ResourceCatalogue` | Retain; align with the signed-in library experience. |
| `/login`, `/admin/login`, `/register`, `/reset-password`, `/reset-password/:uid/:token`, `/onboarding`, `/admin/signup` | Auth and setup | Retain flows; refresh visual treatment only. |
| `*` | `NotFound` | Retain. |

The public header currently omits "For Parents" while the footer includes it. Fix the mismatch.

### 4.2 Learner portal

| Route | Page | Current behaviour | Verdict |
| --- | --- | --- | --- |
| `/portal` | `PortalHome` | Greeting, saved/next items, charts and shortcuts. | Rebuild as a task-first "continue learning" home. |
| `/portal/courses` | `PortalCourses` | Lists published courses, modules and lesson titles; marks a lesson complete. No lesson content is shown. | Replace with a real course and lesson experience. |
| `/portal/textbooks` | `Textbooks` | Catalogue grid; "Open" shows a modal that only lists chapter titles and counts. | Replace modal with a chapter reader and reading progress. |
| `/portal/resources` | `PortalResources` | Catalogue of licensed/shared resources. | Improve discovery, filters and preview. |
| `/portal/documents` | `PortalDocuments` | Document list. | Fold into resources or improve as a focused document shelf. |
| `/portal/assignments` | `PortalAssignments` | Read-only `PortalList` table of assignments. No instructions, rubric or submit action in context. | Replace with an assignment workspace. |
| `/portal/submissions` | `PortalSubmissions` | Submission list and submit flow. | Retain logic; redesign the surface and connect it to assignments. |
| `/portal/quizzes` | `PortalQuizzes` | Read-only table of quizzes. No start, attempt or result view. | Replace with a quiz player and results review. |
| `/portal/reports` | `Reports` | Shared reports page. | Improve for learner/guardian language and meaning. |
| `/portal/fees` | `PortalFees` | Invoice/payment view. | Retain; school-office-only data stays read-only here. |
| `/portal/tutor` | `TutorWorkspace` | Governed tutor chat. | Retain policy/throttle; improve placement and citation display. |
| `/portal/remediation` | `PortalRemediation` | Support tasks from analytics rules. | Retain; connect to lessons and practice. |
| `/portal/mastery` | `PortalMastery` | Mastery badges. | Retain; connect to curriculum outcomes. |
| `/portal/communications`, `/portal/notifications`, `/portal/calendar` | Shared message/notification/calendar surfaces | Functional. | Improve hierarchy and empty states. |
| `/portal/study-plan` | `StudyPlanner` | Learner-owned plan. | Retain; integrate with assignments and courses. |
| `/portal/saved-resources` | `SavedResources` | Saved resource list. | Retain. |
| `/portal/offline` | `LowBandwidth` | Documents the low-bandwidth posture. | Retain as a status/settings page, not as a main learning destination. |

**The critical gap:** there is no chapter reader, no lesson player and no quiz player. The backend stores chapter text, chapter exercises, lesson content, media URLs, quiz questions, quiz attempts and auto-grading, but a learner cannot open and work through any of it in the interface. This is not a styling problem; it is the missing core of the product.

### 4.3 Teacher workspace

| Route | Page | Current behaviour | Verdict |
| --- | --- | --- | --- |
| `/admin` | `Dashboard` | One composition for all staff roles: four stat cards, two charts, generic shortcut panels. | Replace with role-specific dashboards. |
| `/admin/teacher-workspace` | `TeacherWorkspaceHome` | Three counters and class cards; every action links into admin CRUD. | Rebuild as the teacher's daily workspace. |
| `/admin/courses`, `/admin/modules`, `/admin/lessons` | `Courses`, `Modules`, `Lessons` | Generic tables; forms ask for raw "Course ID", "Module ID", "Textbook ID". | Replace with a curriculum builder and content editor. |
| `/admin/assignments`, `/admin/submissions`, `/admin/rubrics` | Assessment workflow | Assignment CRUD, submission review, rubric grading dialog. | Retain rubric grading; redesign assignment authoring and marking queue. |
| `/admin/quizzes`, `/admin/questions`, `/admin/exams`, `/admin/results` | Assessment CRUD | Generic tables; questions use JSON option lists. | Replace question builder; keep exam/result data. |
| `/admin/attendance` | `Attendance` | Register marking. | Retain logic; improve class-first flow. |
| `/admin/timetable`, `/admin/events`, `/admin/calendar` | Scheduling | Functional. | Improve visual planning. |
| `/admin/communications` | `Communications` | Messages/announcements. | Retain; improve recipient clarity. |
| `/admin/curriculum` | `Curriculum` | Curriculum CRUD. | Retain data; make usable for planning. |
| `/admin/textbooks`, `/admin/chapters` | Catalogue and chapters | Raw tables and textarea editing. | Replace with publisher/authoring tools. |
| `/admin/offline` | `LowBandwidth` | Status page. | Retain. |

Teacher-facing authoring is the second critical gap. A teacher should not need to know a database identifier to add a lesson to a module.

### 4.4 School administrator

| Area | Routes | Current behaviour | Verdict |
| --- | --- | --- | --- |
| People | `users`, `roles`, `invitations`, `learners`, `teachers`, `guardians`, `teacher-approvals`, `guardian-links` | Mature: search shows name plus unique identifier, edit forms prefill, guardian links are visible and manageable. | Retain workflows; improve information architecture and page layout. |
| Academics | `school`, `departments`, `academic-years`, `terms`, `classes`, `subjects` | Functional CRUD. | Retain; group into a clearer "School setup" area. |
| Operations | `attendance`, `timetable`, `events`, `fees`, `fees/structures`, `fees/invoices`, `fees/payments`, `fees/ledger`, `kemis`, `communications` | Functional; fee ledger is school-office-only. | Retain; improve fee overview and reduce duplicate entry points. |
| Learning | `courses`, `modules`, `lessons`, `assignments`, `quizzes`, `questions`, `exams`, `results`, `rubrics` | Same generic CRUD as teachers. | Share the redesigned curriculum/assessment tools. |
| Insight | `reports`, `analytics`, `mastery`, `early-warning`, `approval`, `data-quality`, `audit` | Functional; charts and snapshots exist. | Retain data; redesign dashboards and report reading. |
| Content | `textbooks`, `chapters`, `resources`, `resource-collections`, `embed-providers` | Shared with platform admins. | Split school library management from platform publishing. |
| Settings | `appearance`, `site-content`, `theme`, `institutions`, `profile` | Functional; institution pages are hidden from users without institution scope. | Retain; simplify the settings hub. |

### 4.5 KLB platform administrator

Today this experience is the school admin shell with institution-scoped pages filtered out. There is no publisher console, no catalogue health view, no entitlement overview beyond a list of institutions, and no platform-wide usage report. The KLB administrator needs a distinct console for:

- catalogue and title management;
- chapter and exercise authoring;
- licence and entitlement management;
- review and approval queue;
- platform adoption and content usage;
- theme and public-content management.

### 4.6 Parent / guardian

Guardians use the portal, see courses/textbooks/documents/submissions/fees and can view reports. Two gaps stand out:

1. The navigation exposes learner-only destinations ("My submissions") and hides none of the learner language, so the guardian experience reads as a learner account with extra permissions.
2. There is no child switcher. A guardian with more than one linked learner cannot change context from the header.

---

## 5. API surface inventory

The API is broad and mostly well-factored. Abbreviated map:

| Prefix | Main resources |
| --- | --- |
| `/api/auth/` | users, roles, admin invitations, CSRF, capabilities, register, login/logout, me, onboarding, dashboard preferences, password change/reset |
| `/api/core/` | audit log, public enquiries, client config, data quality |
| `/api/institutions/` | institutions, types, departments, academic years, terms, classes, subjects, public institutions |
| `/api/learners/`, `/api/teachers/`, `/api/guardians/` | learner records, guardian links and link requests, transfers, teacher approvals, class assignments, lesson plans |
| `/api/academics/` | timetable, school events |
| `/api/attendance/` | attendance records |
| `/api/curriculum/` | frameworks, levels, learning areas, strands, sub-strands, outcomes, competencies, rubrics, rubric levels/criteria, feedback comments, evidence |
| `/api/courses/` | courses, modules, lessons, progress, study plan, assignments, submissions |
| `/api/assessments/` | questions, quizzes, quiz questions, attempts and submit, exams, results |
| `/api/content/` | saved resources, publishers, textbooks, chapters, resources, collections, embed providers, exercises, exercise attempts, access grants, available textbooks, facets, public/portal catalogues, documents |
| `/api/communications/` | announcements, notifications, messages, preferences |
| `/api/analytics/` | snapshots, remediation rules/tasks/interventions, dashboard, cohorts, mastery, my-mastery, early warning, remediation summary/evaluate, my tasks |
| `/api/reports/` | snapshots, school dashboard, analytics, my learners, learner report |
| `/api/fees/` | structures, invoices, payments, my invoices, reconciliation |
| `/api/approval/` | requests, decisions, checklist |
| `/api/kemis/` | exports, mappings |
| `/api/theming/` | palettes, active theme, site content |
| `/api/tutor/` | conversations, messages |
| `/api/integration/` | read-only OneRoster-shaped endpoints |

The API already enforces tenant scope, role capabilities, upload validation, embed allowlists and CSRF. The overhaul should extend this surface, not replace it.

---

## 6. Learning data model

### What exists

- `curriculum`: versioned frameworks, education levels, learning areas, strands, sub-strands, outcomes, competencies, rubrics, rubric criteria/levels, evidence.
- `content`: publishers, digital textbooks, chapters, resources, collections, embed providers, exercises, exercise attempts, access grants.
- `courses`: courses, modules, lessons, lesson progress, study plan, assignments, submissions, submission attempts, criterion scores.
- `assessments`: questions, quizzes, quiz questions, quiz attempts, answers, exams, results.
- `analytics`: mastery badges, remediation rules/tasks, early warning, snapshots.

### What the model supports but the interface does not expose

| Capability | Backend | Frontend |
| --- | --- | --- |
| Chapter reading | `Chapter.content`, resources, exercises | No reader route or component |
| Embedded video/audio | `ContentResource` embed allowlist, `Lesson.media_url` | Resources can render embeds; lessons do not play media |
| Quiz attempt and auto-grading | `QuizAttempt`, `Answer`, `submit` action | No quiz player |
| Exercise attempt | `ExerciseAttempt` | No exercise UI and no server-side grading |
| Rubric feedback | `Rubric`, `SubmissionCriterionScore`, `RubricGradingDialog` | Teacher grading exists; learner feedback view is thin |
| Competency evidence / portfolio | `CompetencyEvidence` | No portfolio surface |
| Recommendations | Remediation rules and tasks | Separate page, not linked to the lesson that needs practice |
| Offline content | Documented low-bandwidth posture only | No offline lesson cache |

### Model gaps that matter for the overhaul

1. **Chapter progress is missing.** Only `LessonProgress` exists. A textbook reader needs chapter-level position and completion, either by linking chapters to lessons or by adding a chapter progress record.
2. **Exercise grading is missing.** `ExerciseAttempt.score` and `completed_at` are read-only and no action computes them. Either implement grading or keep exercises as teacher-marked work; do not ship a score that never changes.
3. **Lesson content is a single text blob.** There is no structured block model (heading, paragraph, image, video, callout, activity). A good reader can start with rendered text and media, but interactive diagrams and inline checks need a block or widget contract.
4. **No content versioning.** Published chapters cannot be revised with a safe preview/rollback cycle.
5. **No reading-time or last-position record** on textbooks/chapters.

These are additive changes. Existing records and endpoints can be preserved.

---

## 7. Design and frontend architecture findings

### Strengths to retain

- Runtime brand ramp with fixed semantic colours (red error, green success, amber warning, blue information).
- Visible labels alongside colour; focus styles, skip link, route focus management and reduced-motion support.
- Small, understandable component set (`Modal`, `DataTable`, `FormField`, `ResourceCatalogue`, `RubricGradingDialog`, `GlobalSearch`).
- Managed public content and theme palettes; no hard-coded marketing copy in most public pages.
- No heavy UI framework; dependency list is intentionally small.

### Problems

1. **One admin shell for three experiences.** The sidebar has 50+ links in six groups. Courses, modules and lessons are three separate destinations; textbooks, chapters, resources, collections and embed providers are five more. This is a database map, not a teacher's or administrator's map.
2. **One learner/guardian shell with a flat list of 17+ links.** No grouping, no "today", no child context, no separation of learning from administration.
3. **Table-first learner surfaces.** `PortalList` renders assignments, quizzes and documents as read-only tables with a generic "View" modal. A table is the wrong primary surface for learning work.
4. **Generic CRUD is used for authoring.** `ManagedResourcePage`/`ResourcePage` are efficient for simple records but unsuitable for courses, chapters, questions, lesson plans and rubrics.
5. **Raw identifiers in forms.** "Course ID", "Module ID" and "Textbook ID" require database knowledge and invite mistakes.
6. **Dashboard repetition.** The same four stat cards and two charts appear for teachers, school admins and platform admins. The copy changes; the information does not.
7. **Responsive coverage is thin.** There are only four layout breakpoints in the whole stylesheet (`1040px`, `760px`, `700px`, plus print/reduced motion). Dense tables and the admin sidebar are the main risk below 700px. The current test viewport cannot verify phone layouts.
8. **A very large global stylesheet.** `global.css` is 1,811 lines and mixes tokens, layout, public pages, portal, admin, tables, forms and print. This slows safe change and makes regressions likely.
9. **Decorative residue.** Particle headline and interaction-enhancement layers still exist. They are not required for learning and should be reduced or removed where they do not carry information.
10. **SVG interface mark.** Both shells fall back to `/mark.svg`. The standing asset rule allows JPG/PNG/WebP for the platform logo. Confirm whether the mark is exempt; otherwise replace it with an approved raster asset.
11. **Navigation inconsistency.** "For Parents" is in the footer but not the public header. "Teacher workspace" appears for teachers and custom roles but the dashboard also contains a "Teaching workspace" panel.
12. **Accessibility is good but not proven.** Semantics, labels and focus handling are strong. Automated checks exist only indirectly; there is no axe or Playwright pass, and assistive-technology review has not been done.

---

## 8. Verdict: keep, improve, replace

### Retain (protect and reuse)

- Django apps, models, migrations and API conventions.
- Session + CSRF authentication, role/capability checks and institution scoping.
- Learner, teacher, guardian, class, subject, term, attendance, fee, KEMIS, approval, audit and notification domains.
- Licence-controlled textbook catalogue and safe embed allowlist.
- Rubric grading, submission attempts, criterion scores and mastery evidence.
- Managed public content, theme palettes and copy migration.
- Upload validation, path checks, error copy and atomic form handling.
- Existing tests as the regression net.
- Accessibility conventions: skip link, route focus, labelled status, reduced motion.

### Improve (keep behaviour, change the surface)

- Public site typography, rhythm, navigation and section density.
- Learner and guardian home pages.
- Reports, analytics, mastery, early warning and remediation presentation.
- Attendance, timetable and calendar flows.
- Communications and notification hierarchy.
- Settings/appearance hub and profile pages.
- Data tables on small screens (responsive card/list treatment).
- Dashboard widget preferences and role-specific content.
- Learner/guardian navigation grouping and child context.
- Empty, loading and error states across the portal.

### Replace (new interface, same data)

- Learner course experience: course overview → module → lesson player → completion.
- Textbook catalogue modal → chapter reader with resources, exercises and reading progress.
- Quiz table → quiz player with attempt, submit, result and feedback.
- Exercise attempt surface (and grading decision).
- Assignment table → assignment workspace with instructions, rubric, submission and feedback.
- Generic course/module/lesson authoring → curriculum builder with pickers instead of raw IDs.
- Question JSON textarea → question builder.
- Teacher workspace counters → daily teaching workspace.
- Single staff dashboard → teacher, school admin and KLB admin dashboards.
- KLB admin shared shell → publisher/library console.
- Admin navigation → task-based groups with fewer top-level destinations.
- `global.css` monolith → layered styles (tokens, base, layout, components, pages) without adding a UI framework.

### Missing (build)

- Chapter/textbook reader and reading progress.
- Lesson media player with prev/next and completion.
- Quiz attempt player with results and explanations.
- Exercise player and a clear grading policy.
- Learner portfolio/evidence view.
- Child switcher for guardians.
- Offline-ready lesson/chapter cache (respecting the documented reversal and write allowlist).
- Recommendations that appear where the learner is working, not only on a separate page.
- Mobile navigation and mobile table alternatives.
- Visual and accessibility regression checks.

---

## 9. Requirement gap matrix

| Requirement | Status | Action |
| --- | --- | --- |
| Interactive digital textbooks | Model exists; no reader | Build reader with chapters, media, activities and progress |
| Chapter-based learning | Chapters exist as records | Add chapter navigation, position, completion |
| Embedded video/audio | Embed allowlist and media URL exist | Render in reader/lesson player with captions/transcripts where supplied |
| Interactive diagrams | Not modelled | Add a minimal, safe widget contract; do not fake diagrams |
| Quizzes | Model and auto-grading exist; no player | Build player and result view |
| Assignments | CRUD and submissions exist | Build assignment workspace and feedback view |
| Competency-based assessment | Outcomes, competencies, rubrics, evidence exist | Surface outcomes on lessons and evidence in portfolio |
| Feedback | Rubric grading exists | Show learner-facing feedback next to the work |
| Recommendations | Remediation rules/tasks exist | Link to the lesson/practice that addresses the gap |
| Progress tracking | Lesson progress and reports exist | Add chapter/quiz/assignment progress in one learner view |
| Portfolios | Evidence model exists | Build learner portfolio |
| Kenyan context (CBC, levels, TVET) | Curriculum framework model exists | Use levels/learning areas in navigation and copy |
| Mobile-first | Four breakpoints, table-heavy | Rebuild layouts around phone/tablet first |
| Low connectivity | Status page and documented posture | Add offline reading cache where safe; keep writes allowlisted |
| Teacher workload | Generic CRUD, thin workspace | Curriculum builder, marking queue, class overview |
| Five distinct experiences | Permissions exist; interfaces do not | Distinct dashboards and navigation per experience |

---

## 10. Proposed target information architecture (Phase 3 input)

### Learner
- **Home** — continue learning, today's work, recent feedback.
- **Learn** — my courses; textbooks; resources.
- **Tasks** — assignments, quizzes, support tasks, study plan.
- **Progress** — mastery, reports, portfolio.
- **Messages** — announcements, notifications, tutor.
- **Account** — profile, fees, saved resources, offline settings.

### Guardian
- **Home** — child summary, upcoming work, recent feedback.
- **Children** — switcher; each child's learning, attendance and reports.
- **Fees**, **Messages**, **Account**.

### Teacher
- **Today** — classes, attendance due, work to mark, messages.
- **Classes** — class overview, learners, attendance, timetable.
- **Plan** — courses, modules, lessons, resources.
- **Assess** — assignments, quizzes, question bank, rubric marking.
- **Progress** — class and learner insight.

### School administrator
- **Overview** — school health, attendance, results, fees, alerts.
- **People** — learners, teachers, guardians, users and roles.
- **Academics** — classes, subjects, terms, timetable.
- **Learning** — courses, content, assessments, approvals.
- **Operations** — fees, communications, events, KEMIS.
- **Settings** — school profile, appearance, data quality, audit.

### KLB administrator
- **Overview** — catalogue and adoption.
- **Catalogue** — titles, chapters, resources, collections, embeds.
- **Review** — approval queue and quality checks.
- **Schools** — institutions, licences and entitlements.
- **Platform** — users, roles, theme, public content, audit.

No new role is introduced. `CUSTOM` remains a capability bundle inside the staff shell.

---

## 11. Phase 4/5 backlog (ordered)

1. Fix the pricing test assertion and re-run both suites. **(done for the assertion)**
2. Create the design layer: page shell, typography scale, spacing, surfaces, form patterns, mobile table pattern.
3. Build the learner reading path: textbook → chapter reader → resources/exercises → progress.
4. Build the lesson player and connect course progress.
5. Build the quiz player, results and feedback.
6. Build the assignment workspace and connect submissions/feedback.
7. Build teacher curriculum builder and question builder.
8. Build the teacher daily workspace and marking queue.
9. Split staff dashboards into teacher, school admin and KLB admin.
10. Build the KLB publisher console and licence views.
11. Rebuild portal navigation, add guardian child switcher, group learner links.
12. Improve report/analytics/mastery/early-warning reading surfaces.
13. Replace the monolithic CSS with layered files; add phone/tablet breakpoints.
14. Add responsive table/list alternatives and verify narrow layouts.
15. Add accessibility and visual regression checks; document AT limitations.
16. Update tests, `DESIGN_SYSTEM.md`, `TESTING_CHECKLIST.md` and the final report.

---

## 12. Verification log

| Item | State |
| --- | --- |
| Frontend pricing assertion | Fixed in `frontend/src/pages/PublicPage.test.jsx`; targeted file passes 8/8. |
| Frontend full suite after fix | Pending re-run. |
| Backend full suite | In progress at time of writing; result to be appended. |
| Django check / migration drift | Clean / no changes. |
| Narrow viewport review | CSS reviewed statically; below 700px cannot be exercised in the current 912px test viewport. |
| Assistive technology | Not tested; requires the owner's AT environment. |
| Visual screenshots | Not used; assessment is based on DOM, computed styles and code. |

---

## 13. Known limitations and risks

- The backend suite result is not yet in this document; it will be appended before Phase 2 closes.
- Chapter/exercise grading semantics need a product decision: auto-grade objective items, teacher-mark open responses, or both. This is a behaviour decision, not an irreversible data change; proceed with the safe default (auto-grade objective, teacher marks the rest).
- Structured lesson blocks, chapter progress and content versioning are additive schema changes. They require migrations and tests, but no destructive migration.
- Offline writing beyond the allowlisted theming paths remains out of scope without extending `ConflictAwareMixin` and adding tests.
- External AI and OneRoster hosts still need approved CSP overrides in production.
- Brand identity and legal copy still need KLB approval.
- No scheduler dependency exists for recurring sync or moderation.

---

## 14. Phase 1 exit statement

The application is a working, well-scoped school platform with strong administrative depth and a weak learning core. The backend already holds most of the data needed for a real digital learning experience. The interface does not expose it: learners cannot read a chapter, watch a lesson, attempt a quiz or build a portfolio, and teachers author content through raw database identifiers. The redesign should therefore preserve the backend and the administrative workflows, replace the learning surfaces and the staff shells, and add the missing reader, player and portfolio paths. Phase 2 benchmarking and the Phase 3 plan proceed from this baseline.
