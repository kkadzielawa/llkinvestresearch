import json
import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.core.serializers.json import DjangoJSONEncoder
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView
from django.urls import reverse

from blog.views import RESEARCH_CATEGORIES

from .forms import ContactForm


logger = logging.getLogger(__name__)


class SEOContextMixin:
    page_title = "LLK Investment Research"
    page_description = (
        "Independent investment research, financial education, and quantitative market analysis."
    )
    og_type = "website"

    def get_json_ld(self):
        return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("page_title", self.page_title)
        context.setdefault("page_description", self.page_description)
        context.setdefault("og_type", self.og_type)
        json_ld = self.get_json_ld()
        if json_ld:
            context["json_ld"] = json.dumps(json_ld, cls=DjangoJSONEncoder)
        return context


class HomeView(SEOContextMixin, TemplateView):
    template_name = "home.html"
    page_title = "LLK Investment Research | Independent Market Notes"
    page_description = (
        "Independent investment research, financial education, and quantitative market analysis."
    )

    def get_json_ld(self):
        home_url = self.request.build_absolute_uri(reverse("home"))
        organization = {
            "@type": "Organization",
            "@id": f"{home_url}#organization",
            "name": "LLK Investment Research",
            "url": home_url,
            "logo": self.request.build_absolute_uri("/static/img/logo.png"),
        }
        website = {
            "@type": "WebSite",
            "@id": f"{home_url}#website",
            "name": "LLK Investment Research",
            "url": home_url,
            "publisher": {"@id": f"{home_url}#organization"},
        }
        return {
            "@context": "https://schema.org",
            "@graph": [organization, website],
        }


class ResearchPageView(SEOContextMixin, TemplateView):
    template_name = "research.html"
    page_title = "Research | LLK Investment Research"
    page_description = (
        "Explore LLK Investment Research by equities, commodities, macroeconomics, "
        "fixed income, digital assets, and market commentary."
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = [
            {
                **category,
                "url": reverse("research_category", args=[category["slug"]]),
            }
            for category in RESEARCH_CATEGORIES
        ]
        context["breadcrumbs"] = [
            {"label": "Home", "url_name": "home"},
            {"label": "Research"},
        ]
        return context


class SectionLandingPageView(SEOContextMixin, TemplateView):
    template_name = "section_landing.html"
    page_eyebrow = ""
    page_heading = ""
    page_copy = ""
    empty_state = ""
    cards = ()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_eyebrow"] = self.page_eyebrow
        context["page_heading"] = self.page_heading
        context["page_copy"] = self.page_copy
        context["empty_state"] = self.empty_state
        context["cards"] = self.cards
        context["breadcrumbs"] = [
            {"label": "Home", "url_name": "home"},
            {"label": self.page_eyebrow},
        ]
        return context


class LearnPageView(SectionLandingPageView):
    page_title = "Financial Education | LLK Investment Research"
    page_description = (
        "Financial education and risk-aware material from LLK Investment Research."
    )
    page_eyebrow = "Financial education"
    page_heading = "Build a clearer framework for markets."
    page_copy = (
        "Learning material is organized around market structure, research methods, "
        "and the risks involved in investment decisions."
    )
    cards = (
        {
            "eyebrow": "Editorial series",
            "title": "Options Study",
            "copy": "An archive for options setups, scenario planning, and risk definitions.",
            "url_name": "options_study",
            "link_label": "Open Options Study",
        },
    )


class QuantitativeResearchPageView(SectionLandingPageView):
    page_title = "Quantitative Research | LLK Investment Research"
    page_description = (
        "Quantitative research publications and methods from LLK Investment Research."
    )
    page_eyebrow = "Quantitative Research"
    page_heading = "Quantitative work, presented with its context."
    page_copy = (
        "This section is reserved for quantitative research, methods, and published findings."
    )
    empty_state = "No quantitative research has been published yet."


class DashboardsPageView(SectionLandingPageView):
    page_title = "Market Dashboards | LLK Investment Research"
    page_description = "Published market dashboards from LLK Investment Research."
    page_eyebrow = "Dashboards"
    page_heading = "Market views in one place."
    page_copy = (
        "This section is the index for market dashboards published by LLK Investment Research."
    )
    empty_state = "No market dashboards have been published yet."


class AboutPageView(SEOContextMixin, TemplateView):
    template_name = "about.html"
    page_title = "About | LLK Investment Research"
    page_description = (
        "About LLK Investment Research and its independent market research approach."
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["breadcrumbs"] = [
            {"label": "Home", "url_name": "home"},
            {"label": "About"},
        ]
        return context


class ContactView(SEOContextMixin, FormView):
    template_name = "contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("contact")
    page_title = "Contact Konrad Kadzielawa | LLK Investment Research"
    page_description = (
        "Get in touch about research, collaboration, or a market question "
        "worth exploring."
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["contact_email"] = settings.CONTACT_EMAIL
        context["linkedin_url"] = "https://www.linkedin.com/in/konradkadzielawa/"
        context["breadcrumbs"] = [
            {"label": "Home", "url_name": "home"},
            {"label": "About", "url_name": "about"},
            {"label": "Contact"},
        ]
        return context

    def form_valid(self, form):
        cleaned_data = form.cleaned_data
        phone = cleaned_data.get("phone") or "Not provided"
        body = (
            f"Name: {cleaned_data['name']}\n"
            f"Email: {cleaned_data['email']}\n"
            f"Phone: {phone}\n\n"
            f"{cleaned_data['message']}"
        )
        email = EmailMessage(
            subject=f"Website inquiry from {cleaned_data['name']}",
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=settings.CONTACT_FORM_RECIPIENTS,
            reply_to=[cleaned_data["email"]],
        )

        try:
            email.send(fail_silently=False)
        except Exception:
            logger.exception("Contact form email delivery failed")
            messages.error(
                self.request,
                "Sorry, your message could not be sent. Please try again later.",
            )
            return self.render_to_response(self.get_context_data(form=form))

        messages.success(
            self.request,
            "Thanks for reaching out. Your note has been sent successfully.",
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the highlighted fields and try again.")
        return super().form_invalid(form)
