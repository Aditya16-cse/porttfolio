from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Project(models.Model):
    class ProjectType(models.TextChoices):
        GRAPHIC_DESIGN = "graphic-design", "Graphic Design"
        WEB_DEVELOPMENT = "web-development", "Web Development"

    class WorkScope(models.TextChoices):
        PERSONAL = "personal", "Personal"
        CLIENT = "client", "Client"

    class CardStyle(models.TextChoices):
        DEFAULT = "", "Default"
        PRODUCT = "product", "Product"
        MONO = "mono", "Monochrome"

    title = models.CharField(max_length=120)
    project_type = models.CharField(max_length=30, choices=ProjectType.choices)
    work_scope = models.CharField(
        max_length=20,
        choices=WorkScope.choices,
        default=WorkScope.PERSONAL,
        help_text="Used to split Graphic Design projects into Personal and Client sections.",
    )
    category = models.CharField(
        max_length=180,
        help_text="Short details shown below the title, e.g. tools or project type.",
    )
    image_url = models.URLField(max_length=500)
    image_alt = models.CharField(max_length=180)
    project_url = models.URLField(max_length=500, blank=True)
    card_style = models.CharField(
        max_length=20,
        choices=CardStyle.choices,
        blank=True,
        default="",
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.title


class BeforeAfterShowcase(models.Model):
    title = models.CharField(max_length=120)
    caption = models.CharField(max_length=200, blank=True)
    after_image_url = models.URLField(
        max_length=500,
        help_text="Final retouched / edited image URL.",
    )
    before_image_url = models.URLField(
        max_length=500,
        blank=True,
        help_text="Optional original 'before' image URL. Leave blank to auto-preview a raw ungraded comparison.",
    )
    image_alt = models.CharField(max_length=180, default="Before and after retouching comparison")
    before_label = models.CharField(max_length=24, default="Before")
    after_label = models.CharField(max_length=24, default="After")
    is_visible = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.title


class Review(models.Model):
    client_name = models.CharField(max_length=100)
    role_or_company = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g. Founder, Studio X or Marketing Lead",
    )
    quote = models.TextField(max_length=600)
    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    project_label = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional project or service tag, e.g. Brand Identity",
    )
    is_visible = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-created_at", "id"]

    def __str__(self):
        return f"{self.client_name} ({self.rating}/5)"


class Inquiry(models.Model):
    class ProjectInterest(models.TextChoices):
        BRANDING = "Brand Identity", "Brand Identity & Logo"
        SOCIAL = "Posters & Social", "Posters & Social Creatives"
        RETOUCH = "Retouching & Editing", "Photo Editing & Retouching"
        WEB = "Web Development", "Website / Web App"
        OTHER = "Other", "Other / General Inquiry"

    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=160)
    project_type = models.CharField(
        max_length=40,
        choices=ProjectInterest.choices,
        default=ProjectInterest.BRANDING,
    )
    message = models.TextField(max_length=2000)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "Inquiries"

    def __str__(self):
        return f"{self.name} — {self.project_type}"


class AnalyticsEvent(models.Model):
    class EventType(models.TextChoices):
        PAGE_VIEW = "page_view", "Portfolio Visit"
        PROJECT_CLICK = "project_click", "Project Click"
        RESUME_OPEN = "resume_open", "Resume Open"
        CONTACT_CLICK = "contact_click", "Contact Click"

    event_type = models.CharField(max_length=24, choices=EventType.choices, db_index=True)
    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="analytics_events",
    )
    label = models.CharField(max_length=140, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        if self.label:
            return f"{self.get_event_type_display()}: {self.label}"
        return self.get_event_type_display()
