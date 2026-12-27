from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

from ckeditor.fields import RichTextField


class ResearchEntryBase(models.Model):
    class PostStatus(models.IntegerChoices):
        DRAFT = 0, "Draft"
        PUBLISHED = 1, "Publish"

    title = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="%(class)s_entries",
    )
    updated_on = models.DateTimeField(auto_now=True)
    content = RichTextField(blank=True, null=True)
    created_on = models.DateTimeField(auto_now_add=True)
    status = models.IntegerField(
        choices=PostStatus.choices,
        default=PostStatus.DRAFT,
    )

    class Meta:
        abstract = True
        ordering = ["-created_on"]

    def __str__(self):
        return self.title


class ResearchCategory(models.TextChoices):
    EQUITIES = "equities", "Equities"
    COMMODITIES = "commodities", "Commodities"
    MACROECONOMICS = "macroeconomics", "Macroeconomics"
    FIXED_INCOME = "fixed-income", "Fixed Income"
    DIGITAL_ASSETS = "digital-assets", "Digital Assets"
    MARKET_COMMENTARY = "market-commentary", "Market Commentary"


POST_RESEARCH_CATEGORY_CHOICES = tuple(
    choice
    for choice in ResearchCategory.choices
    if choice[0] != ResearchCategory.EQUITIES
)


class CategorizedResearchEntryBase(ResearchEntryBase):
    category = models.CharField(
        max_length=32,
        choices=POST_RESEARCH_CATEGORY_CHOICES,
        default=ResearchCategory.MARKET_COMMENTARY,
    )

    class Meta:
        abstract = True
        ordering = ["-created_on"]


class Post(CategorizedResearchEntryBase):
    def get_absolute_url(self):
        return reverse("post_detail", args=[self.slug])


class MicroViewEntry(CategorizedResearchEntryBase):
    category = models.CharField(
        max_length=32,
        choices=[(ResearchCategory.EQUITIES, ResearchCategory.EQUITIES.label)],
        default=ResearchCategory.EQUITIES,
    )

    def get_absolute_url(self):
        return reverse("microview_detail", args=[self.slug])


class OptionsStudyEntry(ResearchEntryBase):
    def get_absolute_url(self):
        return reverse("options_detail", args=[self.slug])
