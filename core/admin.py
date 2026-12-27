from django import forms
from django.contrib import admin
from django.utils.html import format_html

from .models import BeforeAfterShowcase, Inquiry, Project, Review


class ProjectAdminForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = "__all__"
        labels = {
            "work_scope": "Work type (Personal / Client)",
            "project_url": "Live / Hosted URL",
        }
        help_texts = {
            "project_url": (
                "If this project is hosted, paste the full URL (e.g. https://...). "
                "Clicking the project will open it directly in a new browser tab. "
                "Leave blank to show the image preview instead."
            ),
        }


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    form = ProjectAdminForm
    list_display = ("title", "project_type", "work_scope", "category", "hosted_status", "display_order")
    list_filter = ("project_type", "work_scope")
    list_editable = ("work_scope", "display_order")
    search_fields = ("title", "category", "project_url")
    ordering = ("display_order", "id")

    @admin.display(description="Hosted Link")
    def hosted_status(self, obj):
        if obj.project_url:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener noreferrer">Open ↗</a>',
                obj.project_url,
            )
        return "Preview only"


@admin.register(BeforeAfterShowcase)
class BeforeAfterShowcaseAdmin(admin.ModelAdmin):
    list_display = ("title", "before_label", "after_label", "is_visible", "display_order")
    list_filter = ("is_visible",)
    list_editable = ("is_visible", "display_order")
    search_fields = ("title", "caption")
    ordering = ("display_order", "id")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("client_name", "role_or_company", "rating", "project_label", "is_visible", "display_order")
    list_filter = ("is_visible", "rating")
    list_editable = ("is_visible", "display_order")
    search_fields = ("client_name", "role_or_company", "quote", "project_label")
    ordering = ("display_order", "-created_at", "id")


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "project_type", "is_read", "created_at")
    list_filter = ("is_read", "project_type", "created_at")
    list_editable = ("is_read",)
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_at",)
    ordering = ("-created_at", "-id")
