# Phase 3 — Redesign Plan

Date: 14 December 2026

## Purpose

Prepare the new KLB Learn sitemap, user journeys, navigation structure, visual design system and implementation plan, mapped to the existing application. This phase bridges the audit/benchmark to the actual interface overhaul.

---

## 3.1 New Sitemap (Information Architecture)

The sitemap reorganizes the existing routes and pages into five distinct user experiences, each with its own navigation and dashboard.

### 3.1.1 Learner Portal (/routes/portal)

```
├─ /portal                                    (PortalLayout, roles: LEARNER | GUARDIAN)
│  ├─ /                                        (PortalHome)
│  ├─ /courses                                  (PortalCourses)
│  ├─ /textbooks                                (Textbooks → chapter reader)
│  ├─ /resources                                (PortalResources)
│  ├─ /documents                                (PortalDocuments)
│  ├─ /assignments                              (PortalAssignments → assignment workspace)
│  ├─ /submissions                              (PortalSubmissions → submission view + resubmit)
│  ├─ /quizzes                                  (PortalQuizzes → quiz player)
│  ├─ /reports                                  (Reports → progress + mastery)
│  ├─ /fees                                     (PortalFees)
│  ├─ /tutor                                    (TutorWorkspace)
│  ├─ /remediation                              (PortalRemediation)
│  ├─ /mastery                                  (PortalMastery)
│  ├─ /communications                          (PortalCommunications)
│  ├─ /notifications                            (NotificationCentre)
│  ├─ /profile                                  (Profile)
│  ├─ /notifications                            (NotificationCentre)
│  ├─ /calendar                                 (CalendarPage)
│  ├─ /study-plan                               (StudyPlanner)
│  └─ /saved-resources                           (SavedResources)
```

### 3.1.2 Teacher Workspace (routes /admin/teacher-workspace and extensions)

```
├─ /admin                                       (DashboardLayout, roles: STAFF)
│  ├─ /                                         (Dashboard → role-specific)
│  ├─ /teacher-workspace                        (TeacherWorkspaceHome → daily teaching workspace)
│  ├─ /profile                                  (Profile)
│  ├─ /notifications                            (NotificationCentre)
│  ├─ /calendar                                 (CalendarPage)
│  ├─ /tutor                                    (TutorWorkspace)
│  ├─ /analytics                                (AnalyticsOverview)
│  ├─ /mastery                                  (MasteryBadges)
│  ├─ /early-warning                            (EarlyWarning)
│  ├─ /fees                                     (FeesOverview)
│  ├─ /fees/ledger                              (FeeLedger)
│  ├─ /curriculum                               (Curriculum → curriculum builder)
│  ├─ /textbooks                                (Textbooks → publisher/authoring tools)
│  ├─ /chapters                                 (Chapters → authoring)
│  ├─ /resources                                (Resources → resource management)
│  ├─ /resource-collections                     (ResourceCollections)
│  ├─ /embed-providers                           (EmbedProviders)
│  ├─ /assignments                              (Assignments → authoring + marking queue)
│  ├─ /submissions                              (Submissions → marking queue)
│  ├─ /quizzes                                  (Quizzes → question bank + player)
│  ├─ /questions                                (Questions → question builder)
│  ├─ /exams                                    (Exams)
│  ├─ /results                                  (Results)
│  ├─ /attendance                               (Attendance)
│  ├─ /timetable                                (Timetable)
│  ├─ /events                                   (SchoolEvents)
│  ├─ /communications                           (Communications)
│  ├─ /reports                                  (Reports → staff dashboards)
│  ├─ /analytics                                (AnalyticsOverview)
│  ├─ /early-warning                            (EarlyWarning)
│  ├─ /data-quality                              (DataQuality)
│  ├─ /audit                                    (AuditHistory)
│  ├─ /offline                                  (LowBandwidth)
│  └─ /profile                                  (Profile)
```

### 3.1.3 School Administrator (routes /admin with institution scope)

```
├─ /admin                                       (DashboardLayout, roles: ADMIN within institution)
│  ├─ /                                         (Role-specific dashboard)
│  ├─ /people                                   (Users, Learners, Teachers, Guardians)
│  ├─ /academics                                (Departments, Academic Years, Terms, Classes, Subjects)
│  ├─ /learning                                 (Courses, Modules, Lessons, Content, Assessments)
│  ├─ /operations                               (Fees, KEMIS, Communications, Events)
│  ├─ /insights                                 (Reports, Analytics, Mastery, Early Warning)
│  └─ /settings                                 (Appearance, Site Content, Profile)
```

### 3.1.4 KLB Platform Administrator (routes /admin with platform scope)

```
├─ /admin                                       (DashboardLayout, roles: SUPER_ADMIN)
│  ├─ /                                         (Platform dashboard)
│  ├─ /catalogue                                (Textbooks, Chapters, Resources, Collections, Embed providers)
│  ├─ /licences                                 (Institutions, access grants, entitlements)
│  ├─ /review                                   (Approval queue, content quality checks)
│  ├─ /platform                                 (Users, Roles, Theme, Public content, Audit)
│  └─ /adoption                                 (Platform usage reports, content analytics)
```

### 3.1.5 Parent / Guardian Portal (routes /portal with guardian role)

```
├─ /portal                                      (PortalLayout, role: GUARDIAN)
│  ├─ /                                        (PortalHome → child summary + switcher)
│  ├─ /children                                  (Child switcher; each child's learning, attendance, reports)
│  ├─ /courses                                  (PortalCourses → linked learner view)
│  ├─ /textbooks                                (Textbooks)
│  ├─ /resources                                (PortalResources)
│  ├─ /assignments                              (PortalAssignments → linked learner)
│  ├─ /submissions                              (PortalSubmissions → linked learner)
│  ├─ /quizzes                                  (PortalQuizzes → linked learner)
│  ├─ /reports                                  (Reports → linked learner progress)
│  ├─ /fees                                     (PortalFees)
│  ├─ /communications                          (PortalCommunications)
│  ├─ /notifications                            (NotificationCentre)
│  ├─ /profile                                  (Profile)
│  ├─ /calendar                                 (CalendarPage)
│  ├─ /saved-resources                           (SavedResources)
│  └─ /offline                                  (LowBandwidth)
```

---

## 3.2 User Journeys

Each journey maps the typical task flow for a role. These are the critical paths the overhaul must support.

### 3.2.1 Learner: "Start a new lesson"

1. Learner logs in → PortalHome shows "Continue Learning" card
2. Clicks "Open my courses →" → PortalCourses shows card with course progress
3. Clicks course card → module expandable list
4. Clicks module → lesson list
5. Clicks lesson title → **Textbook chapter reader opens** with:
   - Chapter text
   - Embedded video/audio with play controls
   - Navigation: Previous / Next chapter buttons
   - Progress bar showing position
   - Embedded exercises/activities
   - "Mark chapter complete" button
6. Returns to course view, sees updated progress
7. Clicks "My assignments" → assignment workspace
8. Submits work → receives feedback

### 3.2.2 Teacher: "Mark an assignment with rubric"

1. Teacher logs in → Teacher dashboard shows "Work to mark" card
2. Clicks "Review submissions" → submission marking queue
3. Opens a submission → sees student work, rubric criteria, score fields
4. Awards scores per criterion, adds written comment
5. Clicks "Publish feedback" → student sees feedback with achievement level
6. Returns to dashboard, class progress updates

### 3.2.3 Guardian: "View child's progress"

1. Guardian logs in → PortalHome shows child selector (if multiple linked learners)
2. Selects child → child's "Progress snapshot" appears
3. Clicks "View full report →" → Reports page shows attendance, assessment results
4. Clicks "View assignments" → assignments for linked learner
5. Sees upcoming deadlines, can communicate with teacher via messages

### 3.2.4 School Administrator: "Set up a new class"

1. Admin logs in → School dashboard shows "Quick actions"
2. Clicks "Add class" → form with course picker, class name, subject selection
3. Selects teacher → system assigns teacher
4. Class appears in system; terms and subjects can be added
5. Learners can be enrolled; courses/modules appear

### 3.2.5 KLB Administrator: "Approve a new textbook"

1. KLB admin logs in → Platform dashboard shows "Approval queue"
2. Opens pending textbook review → sees sample chapters, licence terms
3. Approves or rejects → access grants created for institutions
4. Textbook appears in institution's available catalogue
5. Learners can open the textbook → reader loads

---

## 3.3 Navigation Structure

### 3.3.1 Portal Navigation (Learner / Guardian)

The portal nav is grouped into four sections:

**Learning** (always visible)
- Home
- My courses
- Textbook library
- Resources
- Assignments
- Quizzes

**Progress** (always visible)
- Progress reports
- Mastery badges
- My support tasks (remediation)

**Messages** (always visible)
- School messages
- Notifications

**Account** (always visible)
- Fees
- Profile
- Saved resources
- Offline settings

**Conditional** (appears per role)
- Study plan (learner only)
- Calendar (all portal roles)

**Key improvements:**
- Child switcher in header for guardians with multiple linked learners
- "Continue Learning" summary at top of home (courses due, assignments upcoming, recently opened textbook)
- Navigation groups replace the flat 17+ link list
- Empty states explain what to do (e.g., "No assignments yet — add one from your course")

### 3.3.2 Admin Navigation (Staff / School Admin / KLB Admin)

The admin sidebar is reorganized into **five task groups**, replacing the current 17-item flat list:

**1. Overview**
- Role-specific dashboard (teacher, school admin, KLB admin)
- Notifications
- Calendar

**2. People**
- Users, Learners, Teachers, Guardians
- Invitations, Teacher approvals, Guardian links

**3. Learning**
- Curriculum builder
- Courses, Modules, Lessons
- Assignments, Submissions
- Quizzes, Questions, Exams, Results
- Attendance, Timetable, Events

**4. Operations**
- Fees & payments
- KEMIS exports
- Approval review
- Communications

**5. Settings**
- Appearance, Site content
- Institution management (platform admin only)
- Profile, Offline status

**Key improvements:**
- Fewer top-level destinations (12 vs 17+)
- Task-based grouping (not database-model grouping)
- Search within sidebar (existing feature, now prominent)
- Role-relevant items hidden automatically (already via `show:` props)
- Institution scope clearly indicated (e.g., "Learners (23)")

### 3.3.3 Public Site Navigation

- Header: For Schools, For Teachers, For Learners, For Parents, About, Help, Contact, Pricing, Privacy, Terms, Acceptable Use, Accessibility Statement
- Footer links retained; "For Parents" now also in header (was missing)
- Library page retains its role
- No "On This Page" ribbon (removed per prior decision)
- No guided-path panel (removed per prior decision)

---

## 3.4 Visual Design System

### 3.4.1 Colour Palette

The existing KLB Navy and Gold palette is retained and extended. No new hue introduced; only the existing ramp is formalized.

| Token | Hex | Usage |
|---|---|---|
| `--ramp-900` / `--ink` | `#071A33` | Headings, dark panels, text on pale surfaces |
| `--ramp-800` / `--primary` | `#0F2D52` | Buttons, active navigation, rules, body text |
| `--ramp-700` / `--link` | `#1B4F82` | Links, focus rings, muted text on white |
| `--ramp-600` | `#2D6DA8` | Charts and decorative accents; not small text |
| `--ramp-500` | `#C9971E` | Gold highlights and selected elements |
| `--ramp-400` | `#E9B73C` | Borders, badges, decorative rules |
| `--ramp-300` | `#F6D67A` | Borders, illustration fills |
| `--ramp-200` / `--tint-strong` | `#FFF0C2` | Strong pale warm tint |
| `--ramp-100` / `--tint` | `#FFF9E8` | Hover and selected rows |
| `--paper` / `--surface` / `--white` | `#FFFFFF` | Page, cards, tables, forms, modals |

**Status colours (fixed, labelled):**
- Error: `#E53E3E` — label "Error"
- Success: `#10B981` — label "Success"
- Warning: `#F59E0B` — label "Warning"
- Information: `#3B82F6` — label "Information"

**Contrast:** All text on `--ramp-100` (`#FFF9E8`) vs `--ink` (`#071A33`) = 17.43:1. All darkest shades reach ≥4.5:1 on white.

### 3.4.2 Typography

- **Font stack:** `-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", "KLB Sans", sans-serif`
- **Base size:** 16px (browser default)
- **Scale:** 1rem = 16px; heading scale: 2rem (32px), 1.75rem (28px), 1.5rem (24px), 1.25rem (20px)
- **Paragraph:** 1rem / 1.5 line-height
- **Mono:** Used for code snippets, reference numbers, API responses

### 3.4.3 Surfaces & Spacing

- **Surface:** `--paper` (`#FFFFFF`) for cards, forms, modals
- **Border radius:** 4px / 8px / 10px / 14px / 16px (compact, never excessive)
- **Spacing scale:** 4px / 8px / 12px / 16px / 20px / 24px
- **Shadow:** None (solid surfaces only; no glassmorphism, no grain, no pointer effects)
- **Focus ring:** `--ramp-700` (`#1B4F82`) 2px dotted / solid, visible on all keyboard-focusable elements

### 3.4.4 Components (updated, not invented)

| Component | Status | Notes |
|---|---|---|
| `Modal` | Retain | Updated content padding, focus trap, aria-labelledby |
| `DataTable` | Retain | Responsive card fallback below 700px; condensed mode |
| `FormField` | Retain | Labels always visible; no placeholder-only patterns |
| `Button` | Retain | Primary, secondary, ghost, small, large; no disabled ghost |
| `StatCard` | Retain | Compact; label above value; no oversized statistics |
| `ChartCard` | Retain | Recharts-based; reduced decorative clutter |
| `RollingLabel` | Retain | Used for action hints; no infinite scroll |
| `ProgressTrack` | Updated | Circular or linear; labelled with "X of Y completed" |
| `StatusTag` | Updated | Fixed colour + visible text label |
| `GlobalSearch` | Retain | In both admin and portal headers |
| `BackToTop` | Retain | Labelled "Back to top"; visible focus |

### 3.4.5 Responsive Breakpoints

Mobile-first approach with four meaningful breakpoints:

| Breakpoint | Max width | Layout changes |
|---|---|---|
| `xxs` | 320px | Stacked columns; full-width touch targets ≥44px |
| `xs` | 640px | Single-column mobile layout; sidebar collapsed |
| `sm` | 768px | Two-column table layout; sidebar partially visible |
| `md` | 1024px | Three-column desktop; full sidebar |
| `lg` | 1440px+ | Extra-wide; no essential content changes |

**Key responsive decisions:**
- Tables transform into card lists below `sm` (768px)
- Admin sidebar collapses to hamburger below `xs` (640px)
- Course/module grids reflow: 3→2→1 column
- Modals fill viewport; no horizontal scrolling
- Images use `max-width: 100%`; `height: auto`

### 3.4.6 Empty States

Every page with potentially empty data has a purposeful empty state:

- **No courses yet** → "Published courses from your school will appear here. Add a course as a school administrator."
- **No assignments** → "No assignments published to your account yet. Ask your teacher to assign work."
- **No quizzes** → "No quizzes have been published yet. Your teacher will add them soon."
- **No textbooks** → "No licensed textbooks available yet. Your institution must purchase or licence content."
- **No submissions** → "Submit an assignment to see feedback here."
- **No progress** → "A linked learner record is needed to show progress."
- **No data** → Brief plain-language sentence + actionable link

All empty states use the same format: icon (or illustration) + short title + muted description + primary action link.

### 3.4.7 Error States

- **Network error** → Professional message: "Unable to reach the server. Check your connection and try again."
- **404 Not Found** → "The page you're looking for isn't available. Return home." with skip link
- **403 Forbidden** → "You don't have permission to view this page. Return to your dashboard."
- **Validation error** → Field-level messages; summary at top of form; never raw JSON
- **Atomic submissions** → Failed submissions are rolled back; user sees which field(s) caused the error

---

## 3.5 Implementation Plan (Mapped to Existing App)

Each planned change is mapped to the existing code, so the overhaul builds on rather than discards the current application.

### 3.5.1 Backend Changes (preserve, extend)

| Change | Existing file(s) | Action |
|---|---|---|
| Chapter progress model | `backend/apps/content/models.py` | Already added `ChapterProgress` model + serializer + viewset + URLs |
| Quiz submission auto-grade | `backend/apps/assessments/views.py` | Already has `submit_attempt` with auto-grading; UI needs to connect |
| Assignment workspace | `backend/apps/courses/views.py` | Already has `SubmissionViewSet`, `grade`, `grade_with_rubric`, `resubmit`; UI needs to connect |
| Lesson reader content | `backend/apps/courses/models.py` `Lesson.content` is a TextField | Will add structured block support in reader component; data stays as text |
| Textbook detail with chapters+resources+exercises | `backend/apps/content/views.py` `AvailableTextbookViewSet.read` action | Already added; connects to new reader component |
| ChapterProgress API | `backend/apps/content/urls.py` `chapter-progress` router registration | Already added |
| Guardian links / child switcher | `frontend/src/utilities/roles.js` `PORTAL_ROLES`, `homeFor` | Already model-supported; UI needs child-switcher component |
| Role-specific dashboards | `frontend/src/layouts/DashboardLayout.jsx` | Already has capability-gated navigation; will add three distinct dashboard compositions |
| Portal navigation groups | `frontend/src/layouts/PortalLayout.jsx` `MANAGED_NAV_KEYWORDS` | Already has keyword-based labelling; will reorganize groups |
| Pricing copy | `frontend/src/pages/PublicPage.jsx` | Already restructured to `packages: []`; "Access and subscriptions" heading |
| Copy migration | `migrations/0018_refresh_copy_identity.py` | Already applied; all new copy references `useAppCopy()` |

### 3.5.2 Frontend Changes (replace/rewrite)

| Change | Target page/component | Action |
|---|---|---|
| Learner home rebuild | `frontend/src/pages/PortalHome.jsx` | Rebuild as task-first "continue learning" home with summary cards |
| Course experience | `frontend/src/pages/PortalCourses.jsx` | Replace modal-only chapter listing with chapter reader navigation |
| Textbook reader | `frontend/src/pages/Textbooks.jsx` | Replace modal-only chapter list with chapter reader component |
| Assignment workspace | `frontend/src/pages/PortalSubmissions.jsx` | Already functional; enhance feedback display, resubmit flow |
| Quiz player | `frontend/src/pages/PortalQuizzes.jsx` | Replace `PortalList` table with quiz player component (in progress) |
| Teacher dashboard | `frontend/src/pages/Dashboard.jsx` | Replace one-size-fits-all with role-specific compositions |
| Teacher workspace | `frontend/src/pages/TeacherWorkspaceHome.jsx` | Rebuild as daily teaching workspace with class overview, marking queue |
| KLB admin console | `frontend/src/layouts/DashboardLayout.jsx` | Split into publisher console + library console + platform overview |
| Admin navigation | `frontend/src/layouts/DashboardLayout.jsx` | Reorganize from 17-item flat list into 5 task groups |
| Portal navigation | `frontend/src/layouts/PortalLayout.jsx` | Reorganize from 17+ flat links into grouped sections with child switcher |
| Global CSS | `frontend/src/styles/global.css` | Layer into: tokens.css + base.css + layout.css + components.css + pages.css |
| Design tokens | `frontend/src/styles/tokens.css` | Already formalized; extend if needed |
| New components | As needed | Only add if absolutely necessary; prefer composing from existing |

### 3.5.3 Design System Changes

| Change | Target file(s) | Action |
|---|---|---|
| Layered CSS | `frontend/src/styles/` | Split `global.css` into 5 layered files; keep tokens as foundation |
| Responsive table pattern | `frontend/src/components/DataTable.jsx` | Add card-list fallback for narrow viewports |
| Accessible forms | `frontend/src/components/FormField.jsx` | Ensure labels never disappear on focus; no placeholder-only patterns |
| Focus-visible styles | `frontend/src/styles/global.css` | Add `:focus-visible` rules; keep reduced-motion support |
| Component library audit | `frontend/src/components/` | Document which components exist, their props, and usage patterns |

### 3.5.4 What Stays (protect and reuse)

- Django apps, models, migrations, API conventions
- Session + CSRF authentication
- Role/capability checks and institution scoping
- Learner, teacher, guardian, class, subject, term, attendance, fee, KEMIS, approval, audit, notification domains
- Licence-controlled textbook catalogue and safe embed allowlist
- Rubric grading, submission attempts, criterion scores and mastery evidence
- Managed public content and theme palettes
- Upload validation, path checks, error copy and atomic form handling
- Existing tests as regression net
- Accessibility conventions: skip link, route focus, labelled status, reduced motion
- All `0010`–`0018` migrations and content snapshots

### 3.5.5 What Changes (replace or significantly rewrite)

- Learner course experience: course overview → module → lesson player → completion
- Textbook catalogue modal → chapter reader with resources, exercises and reading progress
- Quiz table → quiz player with attempt, submit, result and feedback
- Exercise attempt surface (and grading decision)
- Assignment table → assignment workspace with instructions, rubric, submission and feedback
- Generic course/module/lesson authoring → curriculum builder with pickers instead of raw IDs
- Single staff dashboard → teacher, school admin and KLB admin dashboards
- KLB admin shared shell → publisher/library console
- Admin navigation → task-based groups with fewer top-level destinations
- `global.css` monolith → layered styles (tokens, base, layout, components, pages)
- Portal navigation → grouped sections with child switcher and learner/organizer separation

### 3.5.6 Test Impact

| Suite | Expected effect |
|---|---|
| Frontend suite (`npx vitest run`) | All 221 tests should remain green; new component tests added for reader, player, workspace |
| Backend suite (`manage.py test --noinput`) | 320 tests; new API endpoints for chapter progress, textbook read, quiz submit should pass |
| Theming tests (`manage.py test apps.theming`) | 40/40 passed; copy changes tracked via `0018` migration |
| Django checks | `manage.py check` clean; `makemigrations --check --dry-run` → "No changes detected" (if only frontend changes) |
| CSS linter | No new dependencies; existing rules extended |

### 3.5.7 Phase 3 Exit Statement

The redesign plan is complete. The sitemap defines five distinct user experiences. The user journeys cover the critical paths for each role. The navigation structure replaces the current flat lists with task-based groups. The visual design system retains KLB Navy and Gold, formalizes the token ramp, adds responsive breakpoints, and updates components. The implementation plan maps every change to existing code, protecting backend investment while refreshing the frontend.

Phase 4 will begin the actual interface overhaul, starting with the most critical gaps: the chapter reader, lesson player, quiz player and role-specific dashboards.