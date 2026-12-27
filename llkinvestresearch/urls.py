"""llkinvestresearch URL Configuration."""

from django.contrib.sitemaps.views import sitemap
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

from blog import views as blog_views

from .sitemaps import (
    ArchiveSitemap,
    ArticleSitemap,
    MicroViewSitemap,
    OptionsStudySitemap,
    ResearchCategorySitemap,
    StaticPageSitemap,
)
from .views import (
    AboutPageView,
    ContactView,
    DashboardsPageView,
    HomeView,
    LearnPageView,
    QuantitativeResearchPageView,
    ResearchPageView,
)

sitemaps = {
    "pages": StaticPageSitemap,
    "archives": ArchiveSitemap,
    "blog_posts": ArticleSitemap,
    "microview": MicroViewSitemap,
    "options": OptionsStudySitemap,
    "research_categories": ResearchCategorySitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain"), name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap_xml"),
    path("", HomeView.as_view(), name="home"),
    path("research/", ResearchPageView.as_view(), name="research"),
    path(
        "research/<slug:category_slug>/",
        blog_views.ResearchCategoryList.as_view(),
        name="research_category",
    ),
    path("learn/", LearnPageView.as_view(), name="learn"),
    path(
        "learn/options-study/",
        blog_views.OptionsStudyList.as_view(),
        name="options_study",
    ),
    path(
        "quantitative-research/",
        QuantitativeResearchPageView.as_view(),
        name="quantitative_research",
    ),
    path("dashboards/", DashboardsPageView.as_view(), name="dashboards"),
    path("about/", AboutPageView.as_view(), name="about"),
    path("microview/", blog_views.MicroViewList.as_view(), name="microview_blog"),
    path(
        "microview/<slug:slug>/",
        blog_views.MicroViewDetail.as_view(),
        name="microview_detail",
    ),
    path(
        "options-study/<slug:slug>/",
        blog_views.OptionsStudyDetail.as_view(),
        name="options_detail",
    ),
    path(
        "options-study/",
        RedirectView.as_view(pattern_name="options_study", permanent=True),
        name="legacy_options_study",
    ),
    path(
        "swing_trading/",
        RedirectView.as_view(pattern_name="options_study", permanent=True),
        name="swing_trading",
    ),
    path(
        "market-analyzer/",
        RedirectView.as_view(pattern_name="dashboards", permanent=True),
        name="market_analyzer",
    ),
    path("contact/", ContactView.as_view(), name="contact"),
    path("blog/", include("blog.urls")),
]
