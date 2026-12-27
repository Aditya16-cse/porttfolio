from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import BeforeAfterShowcase, Inquiry, Project, Review


class PanelLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter your admin username",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        ),
    )

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise forms.ValidationError(
                "Only the portfolio owner account can access this panel.",
                code="not_superuser",
            )


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "title",
            "project_type",
            "work_scope",
            "category",
            "image_url",
            "image_alt",
            "project_url",
            "card_style",
            "display_order",
        ]
        labels = {
            "title": "Project title",
            "project_type": "Category / discipline",
            "work_scope": "Personal or Client work",
            "category": "Short details / tools",
            "image_url": "Preview image URL",
            "image_alt": "Image alt description",
            "project_url": "Live / Hosted URL (optional)",
            "card_style": "Card visual style",
            "display_order": "Display order",
        }
        help_texts = {
            "work_scope": "Splits Graphic Design projects into Personal and Client sub-sections.",
            "category": "Example: Brand identity · Photoshop · Illustrator · 2026",
            "image_url": "Paste a direct image link (https://...) for the project thumbnail.",
            "project_url": "If hosted, paste the full URL. Clicking the project opens it directly in a new tab. Leave blank for image preview.",
            "display_order": "Lower numbers appear first on the portfolio.",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Brand identity for Studio X"}),
            "category": forms.TextInput(attrs={"placeholder": "e.g. Logo · Typography · Photoshop"}),
            "image_url": forms.URLInput(attrs={"placeholder": "https://..."}),
            "image_alt": forms.TextInput(attrs={"placeholder": "Short description of the project image"}),
            "project_url": forms.URLInput(attrs={"placeholder": "https://your-hosted-project.com"}),
            "display_order": forms.NumberInput(attrs={"min": 0, "step": 1}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = [
            "client_name",
            "role_or_company",
            "quote",
            "rating",
            "project_label",
            "display_order",
            "is_visible",
        ]
        labels = {
            "client_name": "Client / Reviewer name",
            "role_or_company": "Role or company (optional)",
            "quote": "Review text",
            "rating": "Rating (1–5)",
            "project_label": "Project or service tag (optional)",
            "display_order": "Display order",
            "is_visible": "Show on portfolio",
        }
        help_texts = {
            "role_or_company": "e.g. Founder, Studio X or Senior Mentor",
            "project_label": "e.g. Brand Identity, Social Media Creatives",
            "display_order": "Lower numbers appear first.",
        }
        widgets = {
            "client_name": forms.TextInput(attrs={"placeholder": "e.g. Rahul Verma"}),
            "role_or_company": forms.TextInput(attrs={"placeholder": "e.g. Founder, Aura Coffee"}),
            "quote": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Write the genuine feedback shared by your client or mentor...",
                }
            ),
            "rating": forms.Select(
                choices=[(5, "5 Stars"), (4, "4 Stars"), (3, "3 Stars"), (2, "2 Stars"), (1, "1 Star")]
            ),
            "project_label": forms.TextInput(attrs={"placeholder": "e.g. Logo & Social Kit"}),
            "display_order": forms.NumberInput(attrs={"min": 0, "step": 1}),
        }


class InquiryForm(forms.ModelForm):
    # Subtle honeypot field to catch automated spam bots silently
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "aria-hidden": "true",
            }
        ),
    )

    class Meta:
        model = Inquiry
        fields = ["name", "email", "project_type", "message"]
        labels = {
            "name": "Your name",
            "email": "Email address",
            "project_type": "What do you need?",
            "message": "Project details",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Ananya Verma", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@company.com", "autocomplete": "email"}),
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Share your goals, timeline, or any references...",
                }
            ),
        }


class BeforeAfterForm(forms.ModelForm):
    class Meta:
        model = BeforeAfterShowcase
        fields = [
            "title",
            "caption",
            "after_image_url",
            "before_image_url",
            "image_alt",
            "before_label",
            "after_label",
            "display_order",
            "is_visible",
        ]
        labels = {
            "title": "Showcase title",
            "caption": "Short caption (optional)",
            "after_image_url": "Final 'After' image URL",
            "before_image_url": "Original 'Before' image URL (optional)",
            "image_alt": "Image alt description",
            "before_label": "Left label",
            "after_label": "Right label",
            "display_order": "Display order",
            "is_visible": "Show on portfolio",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Product Color Grading & Retouch"}),
            "caption": forms.TextInput(attrs={"placeholder": "e.g. Raw studio capture → warm editorial finish"}),
            "after_image_url": forms.URLInput(attrs={"placeholder": "https://..."}),
            "before_image_url": forms.URLInput(attrs={"placeholder": "https://... (optional)"}),
            "image_alt": forms.TextInput(attrs={"placeholder": "Description of the retouch comparison"}),
            "display_order": forms.NumberInput(attrs={"min": 0, "step": 1}),
        }
