# Design system

**Current direction:** normal web app only. The PWA/offline UI (sync banners,
queued-change notices and the dedicated sync page) was removed. The visual
system below describes the current palette and interaction conventions; earlier
palette states are recorded historically. The homepage, sign-in and registration
headlines are ordinary, always-visible `<h1>` elements; the earlier canvas
particle headline is unused historical code. See
`README.md` and `SECURITY_AUDIT.md`. The optional low-bandwidth screen uses the
same status colours and does not reintroduce PWA UI; see
`OFFLINE_MODE_REVERSAL.md`.

## Runtime palette model

The palette is no longer a set of literals duplicated across CSS and JavaScript.
The Django `apps.theming` catalogue owns the palettes and the single active
selection. The frontend fetches `/api/theming/active/` through `ThemeProvider` and
injects `--ramp-900` … `--ramp-100` CSS custom properties onto `:root`. There is
no theme cache by default; a failed theme fetch falls back to the local ramp.
If low-bandwidth mode is enabled, only the allowlisted public theme read may be
cached. Brand and
action tokens in `frontend/src/styles/tokens.css` alias those ramp variables, so
a palette change reaches the public site, staff admin, learner/guardian portal,
charts and browser theme colour without component edits. Status colours are
fixed so error, success, warning and info keep their familiar meanings.

- `backend/apps/theming/` — palette model, validation, public active read and
  admin CRUD/activation endpoints.
- `frontend/src/context/ThemeContext.jsx` — fetches, caches and applies the
  active palette.
- `frontend/src/styles/tokens.css` — semantic aliases plus the KLB Navy and Gold
  fallback ramp used before the API responds or when the request fails.
- `frontend/src/styles/palette.js` — helpers that derive CSS variables, chart
  series colours and WCAG contrast values from the active palette.

The original extraction and approval record for Ocean Blue Serenity is
`docs/OCEAN_PALETTE.md`; its earlier active state is historical. Earlier passes
seeded eight built-in palettes, including Plum Harvest. **Current status
(27 November 2026):** the catalogue has nine built-ins. The ninth is
**KLB Navy and Gold** (`klb-navy-gold`), which follows the supplied blueprint and
is both the active selection and fresh-install default after the local
`theming.0011_navy_gold_and_managed_ui` migration. Administrators can apply any
palette from **Administration → Theme & colours** at `/admin/theme`.
`SUPER_ADMIN` and `ADMIN` can also manage the catalogue; a custom role needs
`admin.access` plus `appearance.manage` (backend-enforced). Learners, guardians
and teachers cannot.

| Palette | Source | Exact swatches kept in the ramp |
|---|---|---|
| Blue Coral Daylight | `new color.png` | `#324376`, `#586BA4`, `#F76C5E`, `#F68E5F`, `#F5DD90` |
| Forest Green | `color 2.png` | `#03440C`, `#036016`, `#04773B`, `#058E3F`, `#069E2D` |
| Citrus Bloom | `color 3.png` | `#FF37A6`, `#43B929`, `#87E752`, `#5CF64A`, `#FFCAE9` |
| Heritage Spice | `color 4.png` | `#034732`, `#008148`, `#EF2917`, `#EF8A17`, `#C6C013` |
| Bright Horizon | `color 5.png` | `#FF5964`, `#35A7FF`, `#6BF178`, `#FFE74C` |
| Plum Harvest | `color 7.png` | `#291720`, `#820263`, `#D90368`, `#04A777`, `#FB8B24` |
| KLB Navy and Gold | Content blueprint | `#0F2D52`, `#1B4F82`, `#2D6DA8`, `#C9971E`, `#E9B73C` |

KLB Navy and Gold's full ramp is 900 `#071A33`, 800 `#0F2D52`, 700 `#1B4F82`,
600 `#2D6DA8`, 500 `#C9971E`, 400 `#E9B73C`, 300 `#F6D67A`, 200 `#FFF0C2`
and 100 `#FFF9E8`. The 900/800/700 text shades reach 17.43:1, 13.84:1 and
8.44:1 on white. Earlier seeding migrations are idempotent and leave the active
selection alone; `theming.0011_navy_gold_and_managed_ui` seeded and activated
this palette and added the managed interface labels.

## Fallback palette hierarchy (KLB Navy and Gold)

These are the fallback values for KLB Navy and Gold. When another palette is
active, the same token roles follow that palette's ramp.

| Step | Token | Default hex | Use |
|---|---|---|---|
| 900 | `--ramp-900` / `--ink` | `#071A33` | Headings, dark panels, text on pale surfaces |
| 800 | `--ramp-800` / `--primary` | `#0F2D52` | Buttons, active navigation, rules, body text |
| 700 | `--ramp-700` / `--link` | `#1B4F82` | Links, focus rings, muted text on white |
| 600 | `--ramp-600` | `#2D6DA8` | Charts and decorative accents; not small text |
| 500 | `--ramp-500` | `#C9971E` | Gold highlights and selected elements |
| 400 | `--ramp-400` | `#E9B73C` | Borders, badges, decorative rules |
| 300 | `--ramp-300` | `#F6D67A` | Borders, illustration fills |
| 200 | `--ramp-200` / `--tint-strong` | `#FFF0C2` | Strong pale warm tint |
| 100 | `--ramp-100` / `--tint` | `#FFF9E8` | Hover and selected rows |
| Page/surface | `--paper` / `--surface` / `--white` | `#FFFFFF` | Page, cards, tables, forms, modals |

Text on pale tints uses `--ink`; the administrator form checks that the three
darkest shades of every palette reach at least 4.5:1 on white.

## Blueprint colour direction

The supplied content blueprint states the intended direction exactly:

> Use KLB's established corporate identity as the reference point. The interface should feel educational and professional, not like a generic technology dashboard.
>
> Navy blue for authority, navigation and important actions.
>
> KLB gold or yellow for highlights and selected elements.
>
> White and warm neutral backgrounds for reading.
>
> Carefully selected supporting colours for assessment results and statuses.
>
> Do not use excessive gradients, meaningless decorative cards or unnecessary animations.

The current runtime palette is KLB Navy and Gold. Administrators can select or
onboard other validated palettes at `/admin/theme`; raw CSS is never accepted,
and every background/text pair must reach 4.5:1 contrast. The status colours
remain fixed red error, green success, amber warning and blue information.
Excessive gradients, decorative scroll indicators, rolling labels, route
entrances and auth-card motion were removed from the public and shared chrome;
labels stay visible before, during and after interaction.

## Semantic states

Status colours are fixed and independent of the active palette, so changing the
brand ramp never changes what a message means: red error (`--bad`), green success
(`--good`), amber warning (`--warn`) and blue info (`--info`). The ramp supplies
brand, action, focus and chart colours.

| State | Border | Background | Text | Extra cue |
|---|---|---|---|---|
| Info | `--info` solid | `--info-bg` | `--info-ink` | Message wording |
| Success | `--good` solid | `--success-bg` | `--good-ink` | Message wording |
| Warning | `--warn` dashed | `--warn-bg` | `--warn-ink` | Message wording |
| Error | `--bad` solid with a heavier left edge | `--error-bg` | `--bad-ink` | Message wording |

Never rely on colour alone. The existing components already render words such
as “Error” and “Warning”; preserve them. The former “Queued offline” notice,
`SyncStatus` banner and dedicated sync page were removed with the offline
queue. A failed mutation now shows an ordinary error and the change remains
unsaved.

## Headlines

The homepage, sign-in and registration headlines are ordinary, always-visible
`<h1>` elements. `frontend/src/components/ParticleHeadline.jsx` and its component
test remain in the repository as unused historical code; they are no longer
imported by any page. This keeps the real heading in the DOM with no canvas,
gradient halo, shimmer or pointer repulsion, and avoids an unnecessary animation
dependency. Keep the real heading when editing copy.

## Type and shape

- Display: Century Gothic / Tw Cen MT / Avenir Next / Segoe UI.
- Body: Century Gothic / Tw Cen MT / Avenir Next / Segoe UI / system UI.
- Mono: Cascadia Code / Consolas — numbers, codes, admission numbers.
- Radius: 8px default, with 4px for small inline marks and 10–16px for panels,
  cards and dialogs. Borders are thin palette tints; the primary rule under page
  headings is the main structural device.
- Century Gothic is the preferred face. The fallbacks keep a calm geometric
  feel where the font is not installed. The values live in
  `frontend/src/styles/tokens.css`.

## Component conventions

- `.notice.info`, `.notice.success`, `.notice.warn` and `.notice.error` use the
  fixed `--info`, `--good`, `--warn` and `--bad` tokens with their matching tinted
  backgrounds; errors also have a heavier left edge.
- `.tag.info`, `.tag.good`, `.tag.warn` and `.tag.bad` use the same fixed status
  colours, independent of the active palette.
- `.stat.secondary` gives a lighter alternative to the default primary stat.
- `button.info` and links use `--link`; the default button stays `--primary`.
- Recharts series come from `useTheme().colors.chart` and attendance/score
  colours from the same derived theme object. No chart hardcodes a hex value.
- Public pages use an announcement → hero → trust strip →
  photographed workspace cards → everyday routines → access table → three-step
  guide with a readiness checklist → progress/insights → accessibility notes →
  library spotlight → interactive role selector → support callout → native
  question list → richer footer rhythm. The former facts strip was removed.
  Selecting a role reveals that role's rights and content; only the selected
  role's workspace link is shown. The shared header is sticky on desktop and
  becomes a labelled **Menu** disclosure on narrow screens; Escape and link
  selection close it, and a signed-in visitor sees a workspace link in place of
  a second sign-in action. Keyboard users can bypass it with a visible-on-focus
  skip link, and a thin reading-position bar marks progress without trapping
  focus. The announcement is dismissible for the current view. Header, footer
  and section wording come from the managed site content document, with local
  defaults in `frontend/src/config/publicSite.js`. Administrators edit it at
  `/admin/appearance` (Words tab; `/admin/site-content` remains an alias);
  components do not hardcode public copy. The footer uses the same safe-link
  rule and keeps registration, sign-in and administration links out of public
  pages. Admin and portal pages reuse the same strong section heads, coloured
  top rules on cards, clear active-navigation fills and compact data tables.
  This is an information-hierarchy pattern only; the KLB palette and copy are
  retained. Locally hosted photographs and the original KLB SVG are credited in
  `docs/ASSET_CREDITS.md`; no external branding is used. The hero, workspace,
  insight and spotlight photographs are administrator-managed slots; the
  homepage and sign-in story share one administrator-managed photograph.
- Clicks, cards and route changes use short easing transitions. They stay under
  200ms, avoid layout shifts and are disabled under `prefers-reduced-motion`.

### Button interactions

The UI uses a small local interaction layer: `RollingLabel` is a static wrapper
with one always-visible accessible label; `AnimatedSubmitButton` keeps its
call-site API without press animation; and `HoldToConfirmButton` gives destructive
actions a measured hold fill with an immediate Enter/Space fallback. Busy
controls show visible labels and set `aria-busy`. Focus rings, reduced-motion
behaviour, dialog semantics, accessible names and the fixed semantic status
colours above are preserved. The blueprint direction removed decorative rolling,
press and route-entrance motion; no animation dependency was added and no generic
AI-looking form template was introduced.

`InteractionEnhancements` keeps only three restrained behaviours: a short
fade-and-rise reveal for sections and cards (threshold 0, so anything entering
the viewport reveals immediately and content stays visible if observation is
unavailable), a compact sticky-chrome shadow after 24px of scroll, and a
labelled back-to-top button after 520px. Pointer-follow magnetic buttons, 3D
card tilt and pointer spotlights were removed: they added motion without helping
navigation. Sticky chrome uses solid surfaces, not frosted glass, and the
workspace search now sits in the admin topbar and portal header instead of a
floating bottom-corner widget.

## Accessibility rule

Every text/background pair used in the UI must reach at least 4.5:1; prefer AAA
where practical. Ramp steps 600, 500, 400 and 300 are decorative only and must
never be used for small text. The palette manager enforces the dark-shade rule
and shows live contrast feedback. Lighthouse scored the public homepage **1.00**
for accessibility, Best Practices and SEO after the palette system was applied. A
re-audit after the second enhancement set also scored **1.00** for all three;
the support callout's small heading needed a light ramp colour on its dark canvas,
which is now applied in both the shipped design and per-section overrides.
