"""Theme palette catalogue, permissions and activation rules."""
import importlib
import json
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.core.constants import Roles
from apps.core.models import AuditLog
from apps.theming.app_content import APP_PAGES
from apps.theming.catalogue import (
    DEFAULT_ACTIVE_SLUG, KLB_NAVY_GOLD, OCEAN_BLUE, PLUM_HARVEST, SWATCH_PALETTES,
)
from apps.theming.models import SiteContent, ThemePalette
from apps.theming.serializers import ThemePaletteSerializer
from apps.theming.site_content import (
    DEFAULT_SITE_CONTENT, PUBLIC_SITE_KEY, default_site_content,
    normalise_site_content, public_site_content,
)

User = get_user_model()


def palette_payload(name="Additional palette"):
    return {
        "name": name,
        "description": "A palette added through the admin API.",
        "source_label": "Administrator entry",
        **{f"shade_{step}": colour for step, colour in OCEAN_BLUE["shades"].items()},
    }


class ThemeManagementTests(APITestCase):
    def setUp(self):
        self.platform = User.objects.create_user(
            username="platform_admin", role=Roles.SUPER_ADMIN
        )
        self.school_admin = User.objects.create_user(
            username="demo_admin", role=Roles.ADMIN
        )
        self.learner = User.objects.create_user(
            username="demo_learner", role=Roles.LEARNER
        )
        self.client = APIClient()

    def test_initial_catalogue_and_public_active_endpoint(self):
        self.assertEqual(ThemePalette.objects.count(), 4 + len(SWATCH_PALETTES))
        self.assertEqual(ThemePalette.objects.filter(is_active=True).count(), 1)

        response = self.client.get(reverse("theme-active"))
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.data["slug"], KLB_NAVY_GOLD["slug"])
        self.assertEqual(response.data["shades"][800], "#0F2D52")
        self.assertTrue(response.data["is_builtin"])

    def test_navy_gold_is_builtin_valid_and_default_active(self):
        self.assertEqual(DEFAULT_ACTIVE_SLUG, KLB_NAVY_GOLD["slug"])
        record = ThemePalette.objects.get(slug=KLB_NAVY_GOLD["slug"])
        self.assertTrue(record.is_builtin)
        self.assertTrue(record.is_active)
        self.assertEqual(record.source_label, KLB_NAVY_GOLD["source_label"])
        for step, colour in KLB_NAVY_GOLD["shades"].items():
            self.assertEqual(record.shades[step], colour)

        payload = {
            "name": record.name,
            "description": record.description,
            "source_label": record.source_label,
            **{f"shade_{step}": colour for step, colour in KLB_NAVY_GOLD["shades"].items()},
        }
        serializer = ThemePaletteSerializer(instance=record, data=payload)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_plum_harvest_remains_available_but_is_not_active(self):
        record = ThemePalette.objects.get(slug=PLUM_HARVEST["slug"])
        self.assertTrue(record.is_builtin)
        self.assertFalse(record.is_active)
        for step, colour in PLUM_HARVEST["shades"].items():
            self.assertEqual(record.shades[step], colour)

    def test_supplied_swatch_palettes_are_builtin_and_valid(self):
        for palette in SWATCH_PALETTES:
            with self.subTest(palette=palette["slug"]):
                record = ThemePalette.objects.get(slug=palette["slug"])
                self.assertTrue(record.is_builtin)
                self.assertFalse(record.is_active)
                self.assertEqual(record.source_label, palette["source_label"])
                for step, colour in palette["shades"].items():
                    self.assertEqual(record.shades[step], colour)

                payload = {
                    "name": record.name,
                    "description": record.description,
                    "source_label": record.source_label,
                    **{
                        f"shade_{step}": colour
                        for step, colour in palette["shades"].items()
                    },
                }
                serializer = ThemePaletteSerializer(instance=record, data=payload)
                self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_platform_and_school_admins_can_change_the_catalogue(self):
        url = reverse("theme-palette-list")
        self.assertEqual(
            self.client.post(url, palette_payload("Unauthenticated"), format="json").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        self.client.force_authenticate(user=self.learner)
        self.assertEqual(
            self.client.post(url, palette_payload("Learner attempt"), format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.school_admin)
        school_response = self.client.post(url, palette_payload("School admin palette"), format="json")
        self.assertEqual(school_response.status_code, status.HTTP_201_CREATED, school_response.data)
        school_palette = ThemePalette.objects.get(pk=school_response.data["id"])
        self.assertEqual(school_palette.created_by, self.school_admin)
        self.assertFalse(school_palette.is_active)

        self.client.force_authenticate(user=self.platform)
        response = self.client.post(url, palette_payload("Custom ramp"), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        created = ThemePalette.objects.get(pk=response.data["id"])
        self.assertEqual(created.created_by, self.platform)
        self.assertFalse(created.is_active)

    def test_palette_validation_checks_hex_format_and_text_contrast(self):
        self.client.force_authenticate(user=self.platform)
        url = reverse("theme-palette-list")

        bad_hex = palette_payload("Bad hex")
        bad_hex["shade_500"] = "#00FF"
        response = self.client.post(url, bad_hex, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
        self.assertIn("shade_500", response.data)

        low_contrast = palette_payload("Low contrast")
        low_contrast["shade_700"] = "#FFFFFF"
        response = self.client.post(url, low_contrast, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
        self.assertIn("shade_700", response.data)

    def test_activation_switches_the_single_active_palette(self):
        sage = ThemePalette.objects.get(slug="sage-green")
        self.client.force_authenticate(user=self.platform)

        response = self.client.post(
            reverse("theme-palette-activate", args=[sage.pk]), {}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertTrue(response.data["is_active"])
        self.assertEqual(ThemePalette.objects.filter(is_active=True).count(), 1)

        self.client.logout()
        active = self.client.get(reverse("theme-active"))
        self.assertEqual(active.data["slug"], "sage-green")
        self.assertEqual(active.data["shades"][100], "#F6FFF8")

    def test_builtin_and_active_palettes_cannot_be_deleted(self):
        self.client.force_authenticate(user=self.platform)
        builtin = ThemePalette.objects.get(slug="ocean-blue-serenity")

        forbidden = self.client.delete(
            reverse("theme-palette-detail", args=[builtin.pk]), format="json"
        )
        self.assertEqual(forbidden.status_code, status.HTTP_400_BAD_REQUEST, forbidden.data)

        created = self.client.post(
            reverse("theme-palette-list"), palette_payload("Temporary palette"), format="json"
        )
        palette_id = created.data["id"]
        self.client.post(
            reverse("theme-palette-activate", args=[palette_id]), {}, format="json"
        )
        forbidden = self.client.delete(
            reverse("theme-palette-detail", args=[palette_id]), format="json"
        )
        self.assertEqual(forbidden.status_code, status.HTTP_400_BAD_REQUEST, forbidden.data)

    def test_public_site_content_defaults_and_admin_edits(self):
        url = reverse("site-content")
        first = self.client.get(url)
        self.assertEqual(first.status_code, status.HTTP_200_OK, first.data)
        self.assertEqual(first.data["roles"]["title"], "Where do you fit?")
        self.assertEqual(first.data["header"]["brand"]["mark"], "KLB")
        self.assertEqual(first.data["header"]["brand"]["name"], "Elimu")
        self.assertEqual(first.data["hero"]["title"], "Give every lesson somewhere to go.")
        self.assertEqual(first.data["footer"]["closingLine"], "Every lesson opens a door.")
        self.assertEqual(
            first.data["publicPages"]["about"]["pageTitle"], "About KLB Elimu"
        )
        self.assertEqual(first.data["library"]["booksTitle"], "Books to explore")
        self.assertEqual(
            first.data["publicPages"]["library"]["ui"]["bookSearchPlaceholder"],
            "Search by book title, subject, grade or keyword...",
        )
        self.assertEqual(
            first.data["publicPages"]["ui"]["siteAnnouncement"], "Site announcement",
        )
        self.assertEqual(first.data["hero"]["imageSrc"], "/images/hero-community.png")
        self.assertNotIn("facts", first.data)
        self.assertEqual(
            [card["key"] for card in first.data["roles"]["cards"]],
            ["learners", "guardians", "teachers"],
        )

        self.client.force_authenticate(user=self.learner)
        denied = self.client.patch(url, {"content": {}}, format="json")
        self.assertEqual(denied.status_code, status.HTTP_403_FORBIDDEN)

        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["footer"]["name"] = "Our school learning site"
        content["roles"]["title"] = "Find your place here"
        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertEqual(saved.data["footer"]["name"], "Our school learning site")

        self.client.force_authenticate(user=self.school_admin)
        styled = self.client.patch(
            url,
            {"content": {"styles": {"hero": {"background": "#123456", "text": "#FFFFFF"}}}},
            format="json",
        )
        self.assertEqual(styled.status_code, status.HTTP_200_OK, styled.data)
        self.assertEqual(styled.data["styles"]["hero"]["background"], "#123456")
        self.assertEqual(styled.data["footer"]["name"], "Our school learning site")

        self.client.logout()
        public = self.client.get(url)
        self.assertEqual(public.data["footer"]["name"], "Our school learning site")
        self.assertEqual(public.data["roles"]["title"], "Find your place here")
        self.assertEqual(public.data["styles"]["hero"]["text"], "#FFFFFF")
        self.assertEqual(SiteContent.objects.count(), 1)
        self.assertTrue(AuditLog.objects.filter(action="site_content.updated").exists())

    def test_section_styles_are_allowlisted_and_legible(self):
        url = reverse("site-content")
        self.client.force_authenticate(user=self.platform)

        injected = self.client.patch(
            url,
            {"content": {"styles": {"hero": {"background": "url(javascript:alert(1))"}}}},
            format="json",
        )
        self.assertEqual(injected.status_code, status.HTTP_400_BAD_REQUEST, injected.data)
        self.assertIn("styles.hero.background", str(injected.data))

        unsafe = self.client.patch(
            url,
            {"content": {"styles": {"hero": {"background": "#FFFFFF", "text": "#FFFFFF"}}}},
            format="json",
        )
        self.assertEqual(unsafe.status_code, status.HTTP_400_BAD_REQUEST, unsafe.data)
        self.assertIn("4.5:1", str(unsafe.data))

        saved = self.client.patch(
            url,
            {
                "content": {
                    "styles": {
                        "tutor": {
                            "background": "#102A43",
                            "text": "#FFFFFF",
                            "accent": "#FFB067",
                            "radius": "8px",
                            "spacing": "compact",
                            "customCss": "body{display:none}",
                        },
                    },
                },
            },
            format="json",
        )
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        tutor = saved.data["styles"]["tutor"]
        self.assertEqual(tutor["background"], "#102A43")
        self.assertEqual(tutor["radius"], "8px")
        self.assertEqual(tutor["spacing"], "compact")
        self.assertNotIn("customCss", tutor)

        self.client.logout()
        public = self.client.get(url)
        self.assertEqual(public.data["styles"]["tutor"]["accent"], "#FFB067")
        self.assertNotIn("customCss", str(public.data["styles"]))

    def test_retired_content_manager_preview_never_returns(self):
        url = reverse("site-content")
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["roles"]["cards"] = list(content["roles"]["cards"]) + [{
            "key": "content",
            "label": "Content managers",
            "title": "Curate learning resources",
            "copy": "Retired preview.",
            "to": "/login?role=CONTENT_MANAGER",
            "action": "Content manager workspace",
            "rights": [],
            "content": [],
        }]

        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        saved_keys = [card["key"] for card in saved.data["roles"]["cards"]]
        self.assertNotIn("content", saved_keys)

        self.client.logout()
        public = self.client.get(url)
        self.assertEqual(
            [card["key"] for card in public.data["roles"]["cards"]],
            ["learners", "guardians", "teachers"],
        )
        self.assertNotIn("Content managers", str(public.data["roles"]["cards"]))

    def test_retired_offline_queue_nav_item_never_returns(self):
        url = reverse("site-content")
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["app"]["portalNav"] = list(content["app"]["portalNav"]) + [
            {"key": "sync", "label": "Offline queue"},
        ]

        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertNotIn("sync", [item["key"] for item in saved.data["app"]["portalNav"]])

        self.client.logout()
        public = self.client.get(url)
        self.assertNotIn("sync", [item["key"] for item in public.data["app"]["portalNav"]])
        self.assertNotIn("Offline queue", str(public.data["app"]["portalNav"]))

    def test_default_public_copy_does_not_promise_offline_behaviour(self):
        copy = str(DEFAULT_SITE_CONTENT).lower()
        for phrase in (
            "sync on reconnect",
            "queued until reconnected",
            "continue offline",
            "works when the network is not",
            "can be made available offline",
        ):
            self.assertNotIn(phrase, copy)
        self.assertIn(
            "download availability depends on the resource licence",
            copy,
        )

    def test_retired_quick_facts_never_return(self):
        url = reverse("site-content")
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["facts"] = [
            {"value": "14", "label": "connected application modules"},
            {"value": "Offline", "label": "changes queued until reconnected"},
        ]

        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertNotIn("facts", saved.data)

        self.client.logout()
        public = self.client.get(url)
        self.assertNotIn("facts", public.data)
        self.assertNotIn("connected application modules", str(public.data))

    def test_platform_admin_can_upload_and_publish_homepage_photo(self):
        buffer = BytesIO()
        Image.new("RGB", (800, 450), color="blue").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "hero.png", buffer.getvalue(), content_type="image/png",
        )
        url = reverse("site-hero-image")
        self.client.force_authenticate(user=self.platform)

        response = self.client.post(url, {"image": upload}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

        image_src = response.data["imageSrc"]
        stored_path = image_src.replace("/media/", "", 1)
        self.assertTrue(stored_path.startswith("site-content/hero/hero-"))
        self.assertTrue(default_storage.exists(stored_path))
        self.assertEqual(response.data["content"]["hero"]["imageSrc"], image_src)

        record = SiteContent.objects.get(key=PUBLIC_SITE_KEY)
        self.assertEqual(record.content["hero"]["imageSrc"], image_src)
        self.assertEqual(record.updated_by, self.platform)
        self.assertTrue(AuditLog.objects.filter(
            action="site_content.hero_image_uploaded",
        ).exists())
        default_storage.delete(stored_path)

    def test_platform_admin_can_upload_any_managed_photo_slot(self):
        buffer = BytesIO()
        Image.new("RGB", (800, 450), color="purple").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "progress.png", buffer.getvalue(), content_type="image/png",
        )
        url = reverse("site-image")
        self.client.force_authenticate(user=self.platform)

        response = self.client.post(
            url, {"slot": "insights", "image": upload}, format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

        image_src = response.data["imageSrc"]
        stored_path = image_src.replace("/media/", "", 1)
        self.assertTrue(stored_path.startswith("site-content/insights/insights-"))
        self.assertTrue(default_storage.exists(stored_path))
        self.assertEqual(response.data["content"]["insights"]["imageSrc"], image_src)

        record = SiteContent.objects.get(key=PUBLIC_SITE_KEY)
        self.assertEqual(record.content["insights"]["imageSrc"], image_src)
        self.assertEqual(record.updated_by, self.platform)
        audit = AuditLog.objects.get(action="site_content.image_uploaded")
        self.assertEqual(audit.details["slot"], "insights")
        self.assertEqual(audit.details["path"], stored_path)
        default_storage.delete(stored_path)

    def test_platform_logo_slot_accepts_a_compact_brand_image(self):
        buffer = BytesIO()
        Image.new("RGB", (128, 128), color="navy").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "klb-logo.png", buffer.getvalue(), content_type="image/png",
        )
        self.client.force_authenticate(user=self.platform)

        published = self.client.post(
            reverse("site-image"),
            {"slot": "platform-logo", "image": upload},
            format="multipart",
        )
        self.assertEqual(published.status_code, status.HTTP_201_CREATED, published.data)

        image_src = published.data["imageSrc"]
        stored_path = image_src.replace("/media/", "", 1)
        self.assertTrue(stored_path.startswith("site-content/platform-logo/platform-logo-"))
        self.assertTrue(default_storage.exists(stored_path))
        self.assertEqual(
            published.data["content"]["header"]["brand"]["logoSrc"], image_src,
        )
        record = SiteContent.objects.get(key=PUBLIC_SITE_KEY)
        self.assertEqual(record.content["header"]["brand"]["logoSrc"], image_src)
        self.assertTrue(AuditLog.objects.filter(
            action="site_content.image_uploaded", details__slot="platform-logo",
        ).exists())

        # The relaxed minimum belongs only to the logo slot.
        buffer.seek(0)
        photo = SimpleUploadedFile(
            "small.png", buffer.getvalue(), content_type="image/png",
        )
        rejected = self.client.post(
            reverse("site-image"), {"slot": "hero", "image": photo},
            format="multipart",
        )
        self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("at least 640×360 pixels", str(rejected.data))
        default_storage.delete(stored_path)

    def test_platform_admin_can_remove_and_reset_a_managed_photo(self):
        slot_url = reverse("site-image-slot", args=["workspace-learning"])
        reset_url = reverse("site-image-reset", args=["workspace-learning"])
        self.client.force_authenticate(user=self.platform)

        removed = self.client.delete(slot_url)
        self.assertEqual(removed.status_code, status.HTTP_200_OK, removed.data)
        self.assertEqual(removed.data["imageSrc"], "")
        self.assertEqual(removed.data["content"]["workspaces"]["cards"][0]["image"], "")
        self.assertTrue(AuditLog.objects.filter(
            action="site_content.image_removed", details__slot="workspace-learning",
        ).exists())

        restored = self.client.post(reset_url, {})
        self.assertEqual(restored.status_code, status.HTTP_200_OK, restored.data)
        self.assertEqual(
            restored.data["imageSrc"],
            DEFAULT_SITE_CONTENT["workspaces"]["cards"][0]["image"],
        )
        self.assertTrue(AuditLog.objects.filter(
            action="site_content.image_reset", details__slot="workspace-learning",
        ).exists())

    def test_photo_upload_rejects_unknown_slots(self):
        buffer = BytesIO()
        Image.new("RGB", (800, 450), color="orange").save(buffer, format="PNG")
        upload = SimpleUploadedFile("photo.png", buffer.getvalue(), content_type="image/png")
        self.client.force_authenticate(user=self.platform)

        response = self.client.post(
            reverse("site-image"),
            {"slot": "hero.title", "image": upload},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("slot", str(response.data).lower())
        self.assertFalse(default_storage.exists("site-content/hero.title"))

    def test_photo_upload_rejects_non_images_and_non_admins(self):
        url = reverse("site-hero-image")
        text_file = SimpleUploadedFile(
            "hero.txt", b"not an image", content_type="text/plain",
        )
        self.client.force_authenticate(user=self.platform)
        response = self.client.post(url, {"image": text_file}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("image", str(response.data).lower())

        self.client.force_authenticate(user=self.learner)
        buffer = BytesIO()
        Image.new("RGB", (800, 450), color="green").save(buffer, format="PNG")
        png = SimpleUploadedFile("hero.png", buffer.getvalue(), content_type="image/png")
        forbidden = self.client.post(url, {"image": png}, format="multipart")
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

    def test_school_admin_can_upload_remove_and_reset_managed_photos(self):
        buffer = BytesIO()
        Image.new("RGB", (800, 450), color="green").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "insights.png", buffer.getvalue(), content_type="image/png",
        )
        self.client.force_authenticate(user=self.school_admin)

        published = self.client.post(
            reverse("site-image"),
            {"slot": "insights", "image": upload},
            format="multipart",
        )
        self.assertEqual(published.status_code, status.HTTP_201_CREATED, published.data)
        image_src = published.data["imageSrc"]
        stored_path = image_src.replace("/media/", "", 1)
        self.assertTrue(stored_path.startswith("site-content/insights/insights-"))
        self.assertTrue(default_storage.exists(stored_path))
        record = SiteContent.objects.get(key=PUBLIC_SITE_KEY)
        self.assertEqual(record.content["insights"]["imageSrc"], image_src)
        self.assertEqual(record.updated_by, self.school_admin)

        removed = self.client.delete(reverse("site-image-slot", args=["insights"]))
        self.assertEqual(removed.status_code, status.HTTP_200_OK, removed.data)
        self.assertEqual(removed.data["imageSrc"], "")

        restored = self.client.post(reverse("site-image-reset", args=["insights"]), {})
        self.assertEqual(restored.status_code, status.HTTP_200_OK, restored.data)
        self.assertEqual(
            restored.data["imageSrc"],
            DEFAULT_SITE_CONTENT["insights"]["imageSrc"],
        )
        self.assertTrue(AuditLog.objects.filter(
            action="site_content.image_uploaded", user=self.school_admin,
        ).exists())
        default_storage.delete(stored_path)

    def test_saved_offline_copy_is_sanitised(self):
        url = reverse("site-content")
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["hero"]["description"] = (
            "A single KLB ecosystem for lessons, school records and digital "
            "textbooks. It is built for competency based learning and works "
            "when the network is not."
        )
        content["workspaces"]["cards"][0]["title"] = "Lessons that continue offline"
        content["roles"]["cards"][0]["copy"] = (
            "Open your courses, assignments, quizzes and digital books. Your "
            "work waits safely on the device and syncs when you are back online."
        )
        content["roles"]["cards"][0]["rights"][2] = (
            "Submit work while offline and sync on reconnect"
        )
        content["app"]["portalNav"].append({"key": "sync", "label": "Offline queue"})

        rejected_phrases = (
            "works when the network is not",
            "lessons that continue offline",
            "syncs when you are back online",
            "submit work while offline and sync on reconnect",
        )
        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        for phrase in rejected_phrases:
            self.assertNotIn(phrase, str(saved.data).lower())

        self.client.logout()
        public = self.client.get(url)
        for phrase in rejected_phrases:
            self.assertNotIn(phrase, str(public.data).lower())
        self.assertEqual(
            public.data["workspaces"]["cards"][0]["title"],
            "Learning in one place",
        )
        self.assertIn(
            "download availability depends on the resource licence",
            str(public.data).lower(),
        )

    def test_site_content_rejects_unsafe_links(self):
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["header"]["signInHref"] = "javascript:alert(1)"
        self.client.force_authenticate(user=self.platform)
        response = self.client.patch(
            reverse("site-content"), {"content": content}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
        self.assertIn("header.signInHref", response.data["content"])

        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["hero"]["imageSrc"] = "javascript:alert(1)"
        response = self.client.patch(
            reverse("site-content"), {"content": content}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
        self.assertIn("hero.imageSrc", response.data["content"])

        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["header"]["brand"]["logoSrc"] = "//elsewhere.test/logo.png"
        response = self.client.patch(
            reverse("site-content"), {"content": content}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, response.data)
        self.assertIn("header.brand.logoSrc", response.data["content"])

        content["header"]["brand"]["logoSrc"] = "/media/site-content/platform-logo/klb.png"
        content["header"]["brand"]["logoAlt"] = "KLB Elimu"
        accepted = self.client.patch(
            reverse("site-content"), {"content": content}, format="json"
        )
        self.assertEqual(accepted.status_code, status.HTTP_200_OK, accepted.data)
        self.assertEqual(
            accepted.data["header"]["brand"]["logoSrc"],
            "/media/site-content/platform-logo/klb.png",
        )
        self.assertEqual(accepted.data["header"]["brand"]["logoAlt"], "KLB Elimu")

    def test_public_homepage_extras_are_managed_and_validated(self):
        url = reverse("site-content")
        first = self.client.get(url)
        self.assertEqual(first.status_code, status.HTTP_200_OK, first.data)
        self.assertEqual(first.data["announcement"]["actionHref"], "/library")
        self.assertNotIn("quickLinks", first.data)
        self.assertEqual(first.data["routines"]["items"][1]["key"], "record")
        self.assertEqual(first.data["access"]["columns"], ["Role", "Sees", "Can do"])
        self.assertEqual(len(first.data["accessibility"]["items"]), 3)
        self.assertEqual(first.data["support"]["secondaryHref"], "/#access")
        self.assertEqual(len(first.data["journey"]["checklist"]), 3)
        for section in (
            "announcement", "routines", "access", "accessibility", "support",
        ):
            self.assertIn(section, first.data["styles"])
        self.assertNotIn("quick-links", first.data["styles"])

        self.client.force_authenticate(user=self.platform)
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["announcement"]["text"] = "Term starts on Monday"
        content["support"]["primaryHref"] = "https://example.test/help"
        content["styles"]["support"] = {
            "background": "#123456",
            "text": "#FFFFFF",
            "customCss": "body{display:none}",
        }
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertEqual(saved.data["announcement"]["text"], "Term starts on Monday")
        self.assertEqual(saved.data["support"]["primaryHref"], "https://example.test/help")
        self.assertEqual(saved.data["styles"]["support"]["text"], "#FFFFFF")
        self.assertNotIn("customCss", str(saved.data["styles"]["support"]))

        self.client.logout()
        public = self.client.get(url)
        self.assertEqual(public.data["announcement"]["text"], "Term starts on Monday")

        self.client.force_authenticate(user=self.platform)
        for path, value in (
            ("announcement.actionHref", "javascript:alert(1)"),
            ("support.secondaryHref", "data:text/html,x"),
        ):
            content = deepcopy(DEFAULT_SITE_CONTENT)
            section, field = path.split(".", 1)
            content[section][field] = value
            rejected = self.client.patch(url, {"content": content}, format="json")
            self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST, rejected.data)
            self.assertIn(path, str(rejected.data))

    def test_content_pack_copy_is_present_and_editable(self):
        url = reverse("site-content")
        first = self.client.get(url)
        self.assertEqual(first.status_code, status.HTTP_200_OK, first.data)
        self.assertEqual(
            [link["label"] for link in first.data["header"]["links"]],
            [
                "Home", "For Schools", "For Teachers", "For Learners",
                "Digital Library", "About KLB Elimu", "Help Centre",
            ],
        )
        self.assertEqual(
            first.data["header"]["primaryCtaLabel"], "Get Your School Started"
        )
        self.assertEqual(
            first.data["introduction"]["title"], "A better-connected way to learn."
        )
        self.assertEqual(len(first.data["capabilities"]["cards"]), 4)
        self.assertEqual(first.data["steps"]["title"], "Getting started is straightforward.")
        self.assertEqual(len(first.data["steps"]["steps"]), 5)
        self.assertEqual(first.data["closingCta"]["secondaryLabel"], "Sign in to KLB Elimu")
        self.assertIn("info", first.data["styles"])
        self.assertEqual(
            first.data["messages"]["errors"]["invalidLogin"],
            "We could not verify those sign-in details. Check your username and "
            "password and try again.",
        )

        self.client.force_authenticate(user=self.platform)
        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["publicPages"]["contact"]["title"] = "Talk to our team"
        content["header"]["primaryCtaHref"] = "https://example.test/schools"
        saved = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertEqual(saved.data["publicPages"]["contact"]["title"], "Talk to our team")
        self.assertEqual(
            saved.data["header"]["primaryCtaHref"], "https://example.test/schools"
        )

        content = deepcopy(DEFAULT_SITE_CONTENT)
        content["header"]["primaryCtaHref"] = "javascript:alert(1)"
        rejected = self.client.patch(url, {"content": content}, format="json")
        self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("header.primaryCtaHref", str(rejected.data))

    def test_app_pages_and_pricing_defaults_are_managed(self):
        response = self.client.get(reverse("site-content"))
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(
            response.data["appPages"]["auth"]["signIn"]["heading"], "Welcome back."
        )
        self.assertEqual(
            response.data["appPages"]["dashboards"]["schoolAdmin"]["welcome"],
            "Welcome to [School Name], [First Name].",
        )
        self.assertEqual(response.data["appPages"]["demo"]["assignment"]["total"], 10)
        self.assertEqual(
            response.data["publicPages"]["pricing"]["pageTitle"],
            "Access and subscriptions",
        )
        self.assertEqual(response.data["publicPages"]["pricing"]["packages"], [])
        self.assertIn(
            "Pricing, learner limits, content entitlements",
            response.data["publicPages"]["pricing"]["importantPricingNote"],
        )
        self.assertEqual(
            response.data["publicPages"]["learners"]["features"][2],
            "Download permitted learning materials.",
        )
        self.assertEqual(
            response.data["publicPages"]["help"]["categories"][3]["items"][3],
            "How to download permitted resources.",
        )
        self.assertNotIn("customCss", json.dumps(response.data))

    def test_app_pages_normalisation_is_idempotent(self):
        defaults = default_site_content()
        normalised = normalise_site_content(defaults)
        self.assertEqual(normalised["appPages"], APP_PAGES)
        self.assertEqual(normalised, defaults)

    def test_app_pages_partial_edit_does_not_discard_sibling_copy(self):
        url = reverse("site-content")
        self.client.force_authenticate(user=self.platform)
        saved = self.client.patch(
            url,
            {
                "content": {
                    "appPages": {
                        "auth": {"signIn": {"heading": "Welcome to your class."}}
                    }
                }
            },
            format="json",
        )
        self.assertEqual(saved.status_code, status.HTTP_200_OK, saved.data)
        self.assertEqual(
            saved.data["appPages"]["auth"]["signIn"]["heading"], "Welcome to your class."
        )
        self.assertEqual(
            saved.data["appPages"]["auth"]["signIn"]["submitLabel"], "Sign In"
        )
        self.assertEqual(
            saved.data["appPages"]["dashboards"]["learner"]["welcome"], "Hello, [First Name]."
        )
        self.assertEqual(saved.data["footer"]["name"], "KLB Elimu")

        injected = self.client.patch(
            url,
            {
                "content": {
                    "appPages": {
                        "auth": {"signIn": {"href": "javascript:alert(1)"}}
                    }
                }
            },
            format="json",
        )
        self.assertEqual(injected.status_code, status.HTTP_200_OK, injected.data)
        self.assertNotIn(
            "href", injected.data["appPages"]["auth"]["signIn"]
        )

    def test_app_pages_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0010_add_app_pages_and_pricing"
        )
        original = {
            "header": {"brand": {"name": "Elimu"}},
            "footer": {"infoLinks": [{"label": "Privacy Notice", "href": "/privacy"}]},
            "publicPages": {
                "learners": {
                    "features": [
                        "Find lessons and subjects.",
                        "Read available digital textbooks.",
                        "Access permitted learning materials.",
                    ]
                },
                "help": {
                    "categories": [
                        {"title": "Getting Started", "items": []},
                        {"title": "School Administration", "items": []},
                        {"title": "Teaching and Learning", "items": []},
                        {
                            "title": "Digital Library",
                            "items": [
                                "How to search for a book.",
                                "How to preview a resource.",
                                "How to access licensed content.",
                                "How to access permitted resources.",
                            ],
                        },
                    ]
                },
            },
            "appPages": {"auth": {"signIn": {"heading": "My custom sign-in heading"}}},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.apply_app_pages(apps, None)
        record.refresh_from_db()
        self.assertEqual(
            record.content["appPages"]["auth"]["signIn"]["heading"],
            "My custom sign-in heading",
        )
        self.assertEqual(
            public_site_content(record.content)["appPages"]["dashboards"]["teacher"]["welcome"],
            "Good morning, [Teacher Name].",
        )
        self.assertEqual(
            record.content["publicPages"]["pricing"]["pageTitle"],
            "Plans that fit your school.",
        )
        self.assertEqual(
            record.content["publicPages"]["learners"]["features"][2],
            "Download permitted learning materials.",
        )
        self.assertEqual(
            record.content["publicPages"]["help"]["categories"][3]["items"][3],
            "How to download permitted resources.",
        )
        self.assertEqual(
            record.content["footer"]["infoLinks"][1],
            {"label": "Pricing and Subscriptions", "href": "/pricing"},
        )
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.apply_app_pages(apps, None)
        record.refresh_from_db()
        self.assertEqual(len(record.content["footer"]["infoLinks"]), 2)

        migration.revert_app_pages(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_ui_labels_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0011_navy_gold_and_managed_ui"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "publicPages": {"library": {"pageTitle": "Library"}},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.add_managed_ui(apps, None)
        record.refresh_from_db()
        self.assertEqual(
            record.content["publicPages"]["ui"]["siteAnnouncement"],
            "Site announcement",
        )
        self.assertEqual(
            record.content["publicPages"]["library"]["ui"]["bookSearchPlaceholder"],
            "Search by book title, subject, grade or keyword...",
        )
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.remove_managed_ui(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_about_identity_sync_migration_round_trips_saved_edits(self):
        # 0012 is frozen: this checks the applied snapshot, not current copy.
        migration = importlib.import_module(
            "apps.theming.migrations.0012_sync_about_identity"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "publicPages": {"about": {"pageTitle": "About KLB Elimu"}},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.add_about_identity(apps, None)
        record.refresh_from_db()
        about = record.content["publicPages"]["about"]
        self.assertEqual(about["identityTitle"], "Proposed brand identity")
        self.assertEqual(len(about["identity"]), 5)
        self.assertEqual(about["pageTitle"], "About KLB Elimu")
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.remove_about_identity(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_live_language_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0013_remove_proposed_language"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "footer": {"disclaimer": migration.OLD_DISCLAIMER},
            "hero": {"eyebrow": "A proposed digital learning ecosystem"},
            "publicPages": {
                "about": {
                    "introduction": [migration.OLD_ABOUT_INTRO],
                    "identityTitle": "Proposed brand identity",
                },
                "faq": {
                    "groups": [
                        {
                            "items": [
                                {
                                    "question": "What is KLB Elimu?",
                                    "answer": migration.OLD_FAQ_ANSWER,
                                }
                            ]
                        }
                    ]
                },
                "terms": {"introduction": [migration.OLD_TERMS_INTRO]},
            },
            "auth": {"login": {"footnote": migration.OLD_DISCLAIMER}},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.apply_live_language(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content["footer"]["disclaimer"], "")
        self.assertEqual(
            record.content["hero"]["eyebrow"], "A digital learning ecosystem"
        )
        about = record.content["publicPages"]["about"]
        self.assertEqual(about["introduction"][0], migration.NEW_ABOUT_INTRO)
        self.assertEqual(about["identityTitle"], "Brand identity")
        faq = record.content["publicPages"]["faq"]["groups"][0]["items"][0]
        self.assertEqual(faq["answer"], migration.NEW_FAQ_ANSWER)
        self.assertEqual(
            record.content["publicPages"]["terms"]["introduction"][0],
            migration.NEW_TERMS_INTRO,
        )
        self.assertEqual(record.content["auth"]["login"]["footnote"], "")
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_proposal_language(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_dashboard_roadmap_copy_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0014_remove_dashboard_roadmap_copy"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "dashboards": {
                "klbAdmin": {"sections": [
                    {"title": "Keep me", "copy": "Saved administrator wording."},
                    deepcopy(migration.REMOVALS["dashboards.klbAdmin.sections"][1]),
                ]},
                "schoolAdmin": {"sections": [
                    deepcopy(migration.REMOVALS["dashboards.schoolAdmin.sections"][1]),
                ]},
                "teacher": {"sections": [
                    deepcopy(migration.REMOVALS["dashboards.teacher.sections"][1]),
                ]},
            },
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.remove_roadmap_copy(apps, None)
        record.refresh_from_db()
        for path, (title, _snapshot, _index) in migration.REMOVALS.items():
            parts = path.split(".")
            sections = record.content[parts[0]][parts[1]][parts[2]]
            self.assertNotIn(title, [entry.get("title") for entry in sections])
        self.assertEqual(
            record.content["dashboards"]["klbAdmin"]["sections"][0]["title"],
            "Keep me",
        )
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_roadmap_copy(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_homepage_quick_links_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0015_remove_homepage_quick_links"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "quickLinks": {
                "title": "My saved page links",
                "links": [{"label": "Saved section", "href": "/#saved"}],
            },
            "publicPages": {"ui": {"menu": "Menu", "onThisPage": "My saved label"}},
            "styles": {
                "hero": {"background": "#123456"},
                "quick-links": {"background": "#654321"},
            },
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.remove_homepage_quick_links(apps, None)
        record.refresh_from_db()
        self.assertNotIn("quickLinks", record.content)
        self.assertNotIn("onThisPage", record.content["publicPages"]["ui"])
        self.assertNotIn("quick-links", record.content["styles"])
        self.assertEqual(record.content["publicPages"]["ui"]["menu"], "Menu")
        self.assertEqual(record.content["styles"]["hero"]["background"], "#123456")
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_homepage_quick_links(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_replacement_photo_copy_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0016_update_replacement_photo_copy"
        )
        original = {
            "header": {"brand": {"name": "School Learning"}},
            "footer": {
                "credit": {
                    "linkLabel": "Unsplash",
                    "linkHref": "https://unsplash.com/license",
                },
            },
            "hero": {"imageAlt": "Students and teachers in a school learning space"},
            "workspaces": {
                "cards": [
                    {"imageAlt": "Learner practising a school skill"},
                    {"imageAlt": "Education and school records in use"},
                    {"imageAlt": "Library shelves holding reference books"},
                ],
            },
            "insights": {"imageAlt": "A learner celebrating academic progress"},
            "spotlight": {"imageAlt": "Students studying together with books and notebooks"},
            "portal": {"tutorImageAlt": "A learner thinking through a problem"},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.update_replacement_photo_copy(apps, None)
        record.refresh_from_db()
        content = record.content
        self.assertEqual(content["footer"]["credit"]["linkLabel"], "Pexels")
        self.assertEqual(
            content["footer"]["credit"]["linkHref"], "https://www.pexels.com/license/",
        )
        self.assertEqual(
            content["hero"]["imageAlt"],
            "Illustrative photo of a teacher helping learners in a classroom",
        )
        self.assertEqual(
            content["workspaces"]["cards"][2]["imageAlt"],
            "Illustrative photo of students studying with laptops and books in a library",
        )
        self.assertEqual(
            content["portal"]["tutorImageAlt"],
            "Illustrative photo of a person helping a learner with homework on a laptop",
        )
        self.assertEqual(content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_previous_photo_copy(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_live_copy_refresh_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0017_update_live_copy"
        )
        original = {
            "journey": {
                "description": (
                    "No technical setup is needed to explore the platform. "
                    "Choose your path, open your workspace and build a routine "
                    "that fits your school."
                ),
                "steps": [{"title": "Choose your path"}],
            },
            "roles": {
                "overline": "Choose your path",
                "cards": [{"action": "Guardian workspace", "content": ["Guardian profile"]}],
            },
            "publicPages": {
                "terms": {
                    "note": (
                        "The final Terms of Use must be reviewed and approved "
                        "by KLB's legal team before publication."
                    ),
                },
                "pricing": {
                    "importantPricingNote": (
                        "Final prices, learner limits, content entitlements, "
                        "storage allowances and support terms must be confirmed "
                        "by KLB before these packages are published. Do not "
                        "invent prices or silently assign paid features."
                    ),
                },
            },
            "appPages": {
                "school": {
                    "academicSetup": {
                        "sampleEvents": [
                            "School Opening Day", "Mid-Term Learning Review",
                            "Assessment Period", "Parent Engagement Day",
                            "End-of-Term Activities",
                        ],
                        "sampleNote": (
                            "These are demonstration entries, not an official "
                            "national school calendar:"
                        ),
                    },
                },
                "shared": {
                    "errors": {
                        "somethingWrong": (
                            "We could not complete that action. Try again, or "
                            "contact support if the problem continues. Include "
                            "the reference number shown on this page."
                        ),
                        "submissionFailed": (
                            "Your submission could not be completed. Your work "
                            "may still be saved locally if the activity supports "
                            "offline saving. Check its status before submitting "
                            "again."
                        ),
                    },
                },
            },
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.update_live_copy(apps, None)
        record.refresh_from_db()
        content = record.content
        self.assertEqual(
            content["journey"]["description"],
            "See how each role uses KLB Elimu, then open your workspace.",
        )
        self.assertEqual(content["journey"]["steps"][0]["title"], "Explore by role")
        self.assertEqual(content["roles"]["overline"], "Explore by role")
        self.assertEqual(content["roles"]["cards"][0]["action"], "Parent / guardian workspace")
        self.assertNotIn("note", content["publicPages"]["terms"])
        self.assertEqual(
            content["publicPages"]["pricing"]["importantPricingNote"],
            "For current pricing, learner limits, content entitlements, storage "
            "allowances and support terms, use the Help Centre contact form.",
        )
        self.assertEqual(content["appPages"]["school"]["academicSetup"]["sampleEvents"], [])
        self.assertEqual(content["appPages"]["school"]["academicSetup"]["sampleNote"], "")
        self.assertEqual(
            content["appPages"]["shared"]["errors"]["submissionFailed"],
            "Your submission could not be completed. Check its status before submitting again.",
        )
        self.assertEqual(content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_live_copy(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_copy_identity_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0018_refresh_copy_identity"
        )
        original = deepcopy(DEFAULT_SITE_CONTENT)
        original["hero"]["eyebrow"] = "A digital learning ecosystem"
        original["hero"]["secondaryLabel"] = "School Registration"
        original["capabilities"]["cards"][3]["actionLabel"] = "Explore Parent Access"
        original["audiences"]["parents"]["actionLabel"] = "Explore Parent Access"
        pricing = original["publicPages"]["pricing"]
        pricing["pageTitle"] = "Plans that fit your school."
        pricing["title"] = "Plans that fit your school."
        pricing["introduction"] = list(migration.SHIPPED_PRICING_INTRO)
        pricing["packages"] = [
            {
                "name": name,
                "description": f"{name} description",
                "accessTitle": "Access overview:",
                "access": [],
            }
            for name in migration.SHIPPED_PACKAGE_NAMES
        ]
        original["publicPages"]["accessibility"]["settings"] = list(
            migration.SHIPPED_ACCESSIBILITY_SETTINGS
        )
        original["appPages"]["support"]["accessibility"]["settings"] = list(
            migration.SHIPPED_ACCESSIBILITY_SETTINGS
        )
        original["customAdminWording"] = "Keep this exact note."

        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.update_live_copy(apps, None)
        record.refresh_from_db()
        content = record.content
        self.assertEqual(content["hero"]["eyebrow"], "A digital learning environment")
        self.assertEqual(content["hero"]["secondaryLabel"], "Register your school")
        self.assertEqual(
            content["capabilities"]["cards"][3]["actionLabel"], "See parent access"
        )
        self.assertEqual(
            content["audiences"]["parents"]["actionLabel"], "Open the parent portal"
        )
        self.assertEqual(content["publicPages"]["pricing"]["pageTitle"], "Access and subscriptions")
        self.assertEqual(
            content["publicPages"]["pricing"]["title"], "Access is arranged with KLB."
        )
        self.assertEqual(
            content["publicPages"]["pricing"]["introduction"],
            list(migration.NEW_PRICING_INTRO),
        )
        self.assertEqual(content["publicPages"]["pricing"]["packages"], [])
        self.assertEqual(
            content["publicPages"]["accessibility"]["settings"],
            list(migration.NEW_ACCESSIBILITY_SETTINGS),
        )
        self.assertEqual(
            content["appPages"]["support"]["accessibility"]["settings"],
            list(migration.NEW_ACCESSIBILITY_SETTINGS),
        )
        self.assertEqual(content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.restore_live_copy(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

    def test_frontend_default_pack_matches_backend_defaults(self):
        pack_path = (
            Path(__file__).resolve().parents[4]
            / "frontend" / "src" / "config" / "publicContentPack.json"
        )
        frontend_defaults = json.loads(pack_path.read_text(encoding="utf-8"))
        self.assertEqual(default_site_content(), frontend_defaults)

    def test_default_content_has_no_proposal_wording(self):
        def collect(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, dict):
                for item in value.values():
                    yield from collect(item)
            elif isinstance(value, (list, tuple)):
                for item in value:
                    yield from collect(item)

        joined = " ".join(collect(DEFAULT_SITE_CONTENT)).lower()
        self.assertNotIn("proposed", joined)
        self.assertNotIn("subject to organisational approval", joined)

    def test_content_pack_migration_round_trips_saved_edits(self):
        migration = importlib.import_module(
            "apps.theming.migrations.0009_apply_klb_elimu_content_pack"
        )
        original = {
            "header": {
                "brand": {"name": "Digital Learning Ecosystem"},
                "signInLabel": "Sign in",
            },
            "hero": {"title": "Teaching and learning, connected for Kenyan schools."},
            "customAdminWording": "Keep this exact note.",
        }
        record, _ = SiteContent.objects.get_or_create(
            key=PUBLIC_SITE_KEY, defaults={"content": deepcopy(original)},
        )
        record.content = deepcopy(original)
        record.save(update_fields=["content", "updated_at"])

        migration.apply_content_pack(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content["header"]["brand"]["name"], "Elimu")
        self.assertEqual(record.content["hero"]["title"], "Give every lesson somewhere to go.")
        self.assertEqual(record.content["customAdminWording"], "Keep this exact note.")
        self.assertTrue(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())

        migration.revert_content_pack(apps, None)
        record.refresh_from_db()
        self.assertEqual(record.content, original)
        self.assertFalse(SiteContent.objects.filter(key=migration.BACKUP_KEY).exists())
