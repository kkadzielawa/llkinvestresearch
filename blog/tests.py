from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import MicroViewEntry, OptionsStudyEntry, Post, ResearchCategory


@override_settings(SECURE_SSL_REDIRECT=False)
class MacroViewVisibilityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="konrad",
            email="konrad@example.com",
            password="password123",
        )
        self.published_post = Post.objects.create(
            title="Published Research",
            slug="published-research",
            author=self.user,
            content="<p>Published body</p>",
            status=Post.PostStatus.PUBLISHED,
        )
        self.draft_post = Post.objects.create(
            title="Draft Research",
            slug="draft-research",
            author=self.user,
            content="<p>Draft body</p>",
            status=Post.PostStatus.DRAFT,
        )

    def test_published_post_appears_in_blog_list(self):
        response = self.client.get(reverse("blog"))
        self.assertContains(response, self.published_post.title)

    def test_draft_post_does_not_appear_in_blog_list(self):
        response = self.client.get(reverse("blog"))
        self.assertNotContains(response, self.draft_post.title)

    def test_published_post_detail_returns_200(self):
        response = self.client.get(self.published_post.get_absolute_url())
        self.assertEqual(response.status_code, 200)

    def test_draft_post_detail_returns_404(self):
        response = self.client.get(reverse("post_detail", args=[self.draft_post.slug]))
        self.assertEqual(response.status_code, 404)

    def test_posts_are_ordered_newest_first(self):
        newer_post = Post.objects.create(
            title="Newest Note",
            slug="newest-note",
            author=self.user,
            content="<p>Newest body</p>",
            status=Post.PostStatus.PUBLISHED,
        )
        response = self.client.get(reverse("blog"))
        posts = list(response.context["posts"])
        self.assertEqual(posts[0], newer_post)


@override_settings(SECURE_SSL_REDIRECT=False)
class MicroViewVisibilityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="micro",
            email="micro@example.com",
            password="password123",
        )
        self.published_entry = MicroViewEntry.objects.create(
            title="MicroView Note",
            slug="microview-note",
            author=self.user,
            content="<p>Micro body</p>",
            status=MicroViewEntry.PostStatus.PUBLISHED,
        )
        self.draft_entry = MicroViewEntry.objects.create(
            title="MicroView Draft",
            slug="microview-draft",
            author=self.user,
            content="<p>Draft micro body</p>",
            status=MicroViewEntry.PostStatus.DRAFT,
        )

    def test_published_entry_appears_in_microview_list(self):
        response = self.client.get(reverse("microview_blog"))
        self.assertContains(response, self.published_entry.title)

    def test_draft_entry_does_not_appear_in_microview_list(self):
        response = self.client.get(reverse("microview_blog"))
        self.assertNotContains(response, self.draft_entry.title)

    def test_published_entry_detail_returns_200(self):
        response = self.client.get(self.published_entry.get_absolute_url())
        self.assertEqual(response.status_code, 200)


@override_settings(SECURE_SSL_REDIRECT=False)
class OptionsStudyVisibilityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="options",
            email="options@example.com",
            password="password123",
        )
        self.published_entry = OptionsStudyEntry.objects.create(
            title="Options Study Note",
            slug="options-study-note",
            author=self.user,
            content="<p>Options body</p>",
            status=OptionsStudyEntry.PostStatus.PUBLISHED,
        )
        self.draft_entry = OptionsStudyEntry.objects.create(
            title="Options Study Draft",
            slug="options-study-draft",
            author=self.user,
            content="<p>Draft options body</p>",
            status=OptionsStudyEntry.PostStatus.DRAFT,
        )

    def test_published_entry_appears_in_options_list(self):
        response = self.client.get(reverse("options_study"))
        self.assertContains(response, self.published_entry.title)

    def test_draft_entry_does_not_appear_in_options_list(self):
        response = self.client.get(reverse("options_study"))
        self.assertNotContains(response, self.draft_entry.title)

    def test_published_entry_detail_returns_200(self):
        response = self.client.get(self.published_entry.get_absolute_url())
        self.assertEqual(response.status_code, 200)


@override_settings(SECURE_SSL_REDIRECT=False)
class ResearchCategoryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="researcher",
            email="researcher@example.com",
            password="password123",
        )

    def test_existing_macroview_posts_default_to_market_commentary(self):
        post = Post.objects.create(
            title="MacroView Category Note",
            slug="macroview-category-note",
            author=self.user,
            content="<p>Market commentary</p>",
            status=Post.PostStatus.PUBLISHED,
        )

        self.assertEqual(post.category, ResearchCategory.MARKET_COMMENTARY)
        self.assertContains(
            self.client.get(reverse("research_category", args=["market-commentary"])),
            post.title,
        )
        self.assertContains(self.client.get(reverse("blog")), post.title)

    def test_microview_entries_default_to_equities_and_keep_legacy_urls(self):
        entry = MicroViewEntry.objects.create(
            title="MicroView Category Note",
            slug="microview-category-note",
            author=self.user,
            content="<p>Company note</p>",
            status=MicroViewEntry.PostStatus.PUBLISHED,
        )

        self.assertEqual(entry.category, ResearchCategory.EQUITIES)
        self.assertContains(
            self.client.get(reverse("research_category", args=["equities"])),
            entry.title,
        )
        self.assertEqual(self.client.get(entry.get_absolute_url()).status_code, 200)

    def test_empty_category_has_a_meaningful_empty_state(self):
        response = self.client.get(reverse("research_category", args=["fixed-income"]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No published fixed income research is available yet.")

    def test_unknown_category_returns_404(self):
        self.assertEqual(
            self.client.get(reverse("research_category", args=["unlisted-topic"])).status_code,
            404,
        )
