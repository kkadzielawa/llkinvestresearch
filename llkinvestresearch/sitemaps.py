from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from blog.models import MicroViewEntry, OptionsStudyEntry, Post
from blog.views import RESEARCH_CATEGORIES


class StaticPageSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return [
            "home",
            "research",
            "learn",
            "quantitative_research",
            "dashboards",
            "about",
            "contact",
        ]

    def location(self, item):
        return reverse(item)


class ArchiveSitemap(StaticPageSitemap):
    priority = 0.8

    def items(self):
        return ["blog", "microview_blog", "options_study"]


class ResearchCategorySitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return RESEARCH_CATEGORIES

    def location(self, item):
        return reverse("research_category", args=[item["slug"]])


class PublishedEntrySitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"
    priority = 0.8
    model = None

    def items(self):
        return self.model.objects.filter(status=self.model.PostStatus.PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_on


class ArticleSitemap(PublishedEntrySitemap):
    model = Post
    priority = 0.9


class MicroViewSitemap(PublishedEntrySitemap):
    model = MicroViewEntry


class OptionsStudySitemap(PublishedEntrySitemap):
    model = OptionsStudyEntry
