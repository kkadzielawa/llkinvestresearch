from django.contrib import admin

from .models import MicroViewEntry, OptionsStudyEntry, Post


class ResearchEntryAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "status", "created_on")
    list_filter = ("status",)
    search_fields = ["title", "content"]
    prepopulated_fields = {"slug": ("title",)}


class CategorizedResearchEntryAdmin(ResearchEntryAdmin):
    list_display = ("title", "category", "slug", "status", "created_on")
    list_filter = ("status", "category")


admin.site.register(Post, CategorizedResearchEntryAdmin)
admin.site.register(MicroViewEntry, CategorizedResearchEntryAdmin)
admin.site.register(OptionsStudyEntry, ResearchEntryAdmin)
