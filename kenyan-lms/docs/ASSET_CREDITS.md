# Asset credits

## Photography

The site uses eleven locally hosted, illustrative stock photographs sourced
from Pexels. Nine are active defaults and two are retained assets. They are
ordinary illustrative pictures and are not photographs of Kenyan Literature
Bureau staff, schools, learners or families. Attribution is not required by the
[Pexels License](https://www.pexels.com/license/), but the source URLs are kept
here for traceability. Each source was cropped to `1600×900` and saved under the
existing local filename so component paths and tests remain valid.

| Local file | Used for | Pexels photo | Source image |
|---|---|---|---|
| `frontend/public/images/hero-community.png` | Homepage hero | [40807445](https://www.pexels.com/photo/40807445/), THEO LORDSON | `https://images.pexels.com/photos/40807445/pexels-photo-40807445.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/workspace-skill.jpg` | Learning workspace card | [5940706](https://www.pexels.com/photo/5940706/), Kampus Production | `https://images.pexels.com/photos/5940706/pexels-photo-5940706.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/workspace-education.jpg` | School-day workspace card | [9159042](https://www.pexels.com/photo/9159042/), Mikhail Nilov | `https://images.pexels.com/photos/9159042/pexels-photo-9159042.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/digital-library.jpg` | Digital-publishing workspace card | [16420473](https://www.pexels.com/photo/16420473/), Ludovic Delot | `https://images.pexels.com/photos/16420473/pexels-photo-16420473.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/insight-success.jpg` | Progress insight panel | [5940841](https://www.pexels.com/photo/5940841/), Kampus Production | `https://images.pexels.com/photos/5940841/pexels-photo-5940841.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/hero-students.jpg` | Homepage library spotlight | [35545648](https://www.pexels.com/photo/35545648/), Yusuf Çelik | `https://images.pexels.com/photos/35545648/pexels-photo-35545648.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/signin-time.jpg` | Sign-in story | [8926900](https://www.pexels.com/photo/8926900/), Thirdman | `https://images.pexels.com/photos/8926900/pexels-photo-8926900.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/register-learn.jpg` | Registration story | [4260325](https://www.pexels.com/photo/4260325/), August de Richelieu | `https://images.pexels.com/photos/4260325/pexels-photo-4260325.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/tutor-brain.jpg` | Learner/parent tutor workspace | [6986442](https://www.pexels.com/photo/6986442/), cottonbro studio | `https://images.pexels.com/photos/6986442/pexels-photo-6986442.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/family-progress.jpg` | Retained asset; no longer active | [4260485](https://www.pexels.com/photo/4260485/), August de Richelieu | `https://images.pexels.com/photos/4260485/pexels-photo-4260485.jpeg?auto=compress&cs=tinysrgb&w=1600` |
| `frontend/public/images/teachers-lesson.jpg` | Retained asset; no longer active | [5905554](https://www.pexels.com/photo/5905554/), Katerina Holmes | `https://images.pexels.com/photos/5905554/pexels-photo-5905554.jpeg?auto=compress&cs=tinysrgb&w=1600` |

All active photo slots are administrator-changeable from **Appearance →
Photos**; uploading a file publishes it immediately. The images are served from
`frontend/public/images` rather than hotlinked, so the public site does not
depend on a third-party CDN at runtime. The original files were backed up before
replacement, and the two small reference images `skill 2.jpg` and `image.png`
were not used because they do not meet the managed-photo dimensions. The second
homepage enhancement set added no new photographs: the announcement, routines,
access guide, usability notes, support callout and back-to-top control are text
or CSS only.

## Library artwork

`frontend/public/images/library/covers/` contains 13 original typographic book
covers and `frontend/public/images/library/thumbnails/` contains 12 original
subject thumbnails. They were generated locally for this project from plain
title and subject text; no publisher cover image, book page image or third-party
thumbnail was copied or hotlinked. They are served from the frontend's public
folder, so `/library` has no runtime dependency on an external image host.

The public catalogue records that use this artwork were replaced by
`backend/apps/content/migrations/0003_public_library_thumbnails.py`. Book
metadata was checked against the [Open Textbook Library](https://open.umn.edu/opentextbooks/)
API, and resource records point to public pages from OpenStax, Open Book
Publishers, Portland Community College, the Kenya Institute of Curriculum
Development and the Kenya Education Cloud. The resource pages are links only;
their text, logos and images are not republished here.

### OpenStax licensing (rechecked 26 November 2026)

OpenStax changed its default licence in April 2026: newly released and updated
titles are generally **CC BY-NC-SA 4.0 International**, with limited exceptions.
Check the licence on each individual book page before copying anything. Key
points from the [OpenStax licence page](https://openstax.org/license/) and
[licensing announcement](https://openstax.org/blog/openstax-licensing):

- Attribution: reproduce the book's own **Citation/Attribution** block, which
  includes the "Access for free at …" link. Credit OpenStax, the title and the
  free version on every page or digital equivalent where content is reused.
- OpenStax-owned images, activities and assessments carry the same CC BY-NC-SA
  terms; third-party media may have its own caption credits, which must be kept.
  Uncredited OpenStax art uses "Copyright Rice University, OpenStax, under CC
  BY-NC-SA 4.0 license."
- Noncommercial reuse, adaptation, remixing and translation are allowed if
  derivatives use the same licence. Commercial redistribution and AI/LLM
  training require permission through the
  [OpenStax reuse request form](https://riceuniversity.tfaforms.net/52).
- OpenStax logos, covers and the Rice/OpenStax names are excluded and need
  written consent. No Kenya-specific exception was found; 4.0 International
  applies.

Further references: [OpenStax FAQ](https://openstax.org/faq),
[Terms of Use](https://openstax.org/tos),
[Licensing information help article](https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks),
[Commercial use guidance](https://help.openstax.org/s/article/Commercial-use-under-the-Creative-Commons-License),
and the [licence deed](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Nothing has been copied into the platform yet, so no new attribution notices are
required at this time.

## Illustration

`frontend/public/hero-learning.svg` is an original local SVG illustration of
books, connected profiles and charts. It is retained but is no longer used in
the progress/insights section, which now uses an administrator-managed photo.
It is not derived from the reference site.

## Edukate template assets (CC BY 4.0)

The following illustrative photographs were taken from the user-provided
`Edukate-v1.0.0.zip` package and republished locally under new filenames for the
Edukate-inspired public-site layout:

| Local file | Source file in the ZIP | Use |
|---|---|---|
| `frontend/public/images/edukate-header.jpg` | `img/header.jpg` | Public hero background |
| `frontend/public/images/edukate-about.jpg` | `img/about.jpg` | Library feature image |
| `frontend/public/images/edukate-feature.jpg` | `img/feature.jpg` | Reserved feature image |
| `frontend/public/images/edukate-bg.jpg` | `img/bg-image.jpg` | Reserved section background |
| `frontend/public/images/edukate-page-header.jpg` | `img/page-header.jpg` | Reserved public page header |
| `frontend/public/images/edukate-course-1.jpg` | `img/courses-1.jpg` | Capability card image |
| `frontend/public/images/edukate-course-2.jpg` | `img/courses-2.jpg` | Capability card image |
| `frontend/public/images/edukate-course-3.jpg` | `img/courses-3.jpg` | Capability card image |
| `frontend/public/images/edukate-course-4.jpg` | `img/courses-4.jpg` | Capability card image |

Source: **Edukate — Online Education Website Template** by
[HTML Codex](https://htmlcodex.com/), from
`https://htmlcodex.com/online-education-website-template`. The template package
states that it is licensed under
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
Modification and commercial use are allowed with attribution, so the author and
template credit are kept in the public footer and here. No Bootstrap, jQuery,
Owl Carousel, Font Awesome or Google Fonts dependency was added; only the layout
patterns and licensed image assets were adapted into the existing React/CSS app.

## Reference use

`https://www.zeraki.app/` was consulted only for general public-site information
hierarchy: a strong hero, a small number of product areas and clear role/contact
paths. The earlier facts strip was removed at the user's request. No Zeraki
branding, copy, photographs, SVG assets,
layout files or code were copied. All KLB wording, palette, routes and component
implementations are original to this project.
