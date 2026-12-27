from pathlib import Path

from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.views.decorators.http import require_POST

from .forms import InquiryForm
from .models import AnalyticsEvent, BeforeAfterShowcase, Project, Review


BOT_MARKERS = (
    "bot",
    "crawl",
    "spider",
    "slurp",
    "preview",
    "headless",
    "lighthouse",
    "uptime",
    "curl/",
    "wget/",
)

TRACKABLE_EVENTS = {
    AnalyticsEvent.EventType.PROJECT_CLICK,
    AnalyticsEvent.EventType.RESUME_OPEN,
    AnalyticsEvent.EventType.CONTACT_CLICK,
}


def _should_track(request):
    if getattr(request.user, "is_superuser", False):
        return False
    ua = (request.META.get("HTTP_USER_AGENT") or "").lower()
    if any(marker in ua for marker in BOT_MARKERS):
        return False
    return True


def home(request):
    if request.method == "GET" and _should_track(request):
        AnalyticsEvent.objects.create(event_type=AnalyticsEvent.EventType.PAGE_VIEW)

    services = [
        {
            "number": "01",
            "title": "Graphic design",
            "subtitle": "Branding & Marketing Design",
            "description": "Distinctive logos, poster campaigns, social creatives, and cohesive brand systems built to stand out.",
            "deliverables": [
                "Brand Identity",
                "Logo Design",
                "Posters & Print",
                "Social Creatives",
            ],
            "image": static("images/service-graphic-design.jpg"),
            "alt": "Editorial graphic design flat-lay with embossed cards, geometric prints, color swatches, grid sheet, pen, and brass ruler",
        },
        {
            "number": "02",
            "title": "Web development",
            "subtitle": "Responsive Websites & Web Apps",
            "description": "Fast, responsive websites and dynamic Django applications crafted with typographic precision across every screen.",
            "deliverables": [
                "Responsive UI",
                "Django Backends",
                "Portfolio Sites",
                "Clean Frontend",
            ],
            "image": static("images/service-web-development.jpg"),
            "alt": "Minimalist laptop on a studio desk displaying a dark code editor and responsive website wireframe grid",
        },
    ]
    projects = list(Project.objects.all())
    graphic_design_projects = [
        project for project in projects
        if project.project_type == Project.ProjectType.GRAPHIC_DESIGN
    ]
    client_graphic_projects = [
        project for project in graphic_design_projects
        if project.work_scope == Project.WorkScope.CLIENT
    ]
    personal_graphic_projects = [
        project for project in graphic_design_projects
        if project.work_scope != Project.WorkScope.CLIENT
    ]
    web_development_projects = [
        project for project in projects
        if project.project_type == Project.ProjectType.WEB_DEVELOPMENT
    ]
    reviews = list(Review.objects.filter(is_visible=True))
    showcase = BeforeAfterShowcase.objects.filter(is_visible=True).first()
    if showcase:
        comparison = {
            "title": showcase.title,
            "caption": showcase.caption,
            "after_url": showcase.after_image_url,
            "before_url": showcase.before_image_url or showcase.after_image_url,
            "auto_filter": not bool(showcase.before_image_url),
            "alt": showcase.image_alt,
            "before_label": showcase.before_label or "Before",
            "after_label": showcase.after_label or "After",
        }
    else:
        default_img = static("images/retouch-after.jpg")
        comparison = {
            "title": "Editorial Color Grading & Retouch",
            "caption": "Drag the handle to compare a flat ungraded frame against the warm studio-graded finish.",
            "after_url": default_img,
            "before_url": default_img,
            "auto_filter": True,
            "alt": "Before and after editorial product photography color grading comparison",
            "before_label": "Raw",
            "after_label": "Graded",
        }
    inquiry_form = InquiryForm()
    faqs = [
        {
            "question": "How long does a typical graphic design project take?",
            "answer": "Social media creatives and posters are usually delivered within 1–3 days. Complete brand identity and logo systems take 1–2 weeks depending on scope and revisions.",
        },
        {
            "question": "Which file formats will I receive?",
            "answer": "Print and digital deliverables are provided in high-resolution PNG, JPG, and PDF formats, with editable source files (PSD, SVG, or Canva/Figma link) when included in the project scope.",
        },
        {
            "question": "Do you include revisions?",
            "answer": "Yes — every project includes structured revision rounds so we can fine-tune typography, color, layout, and messaging until the final result feels right.",
        },
        {
            "question": "How do we start a project together?",
            "answer": "Send a quick message via Email or WhatsApp with your goal, timeline, and any references. I'll reply with a clear direction, timeline, and next steps.",
        },
    ]
    capabilities = [
        "Brand Identity",
        "Typography",
        "Logo Systems",
        "Poster Design",
        "Social Media Creatives",
        "Photo Manipulation",
        "Art Direction",
        "Web Design",
        "Django Development",
    ]
    process = [
        ("01", "Discover", "Researching your brand, audience, tone, and goals to establish a sharp creative direction."),
        ("02", "Strategize", "Structuring visual hierarchy, moodboards, content flow, and a clear execution roadmap."),
        ("03", "Design & Build", "Crafting refined visuals, typography, and responsive interfaces with obsessive attention to detail."),
        ("04", "Refine & Deliver", "Reviewing every pixel, testing across devices, and delivering polished, production-ready assets."),
    ]
    skill_groups = [
        {
            "title": "Graphic Design",
            "skills_label": "Core Disciplines",
            "software_label": "Creative Suite",
            "skills": [
                "Social Media Design & Marketing Creatives",
                "Logo Design & Brand Identity",
                "Typography",
                "Color Theory",
                "Photo Editing & Image Manipulation",
                "AI-Assisted Design & Ideation",
            ],
            "software": ["Adobe Photoshop", "Canva", "Figma", "CorelDRAW", "Inkscape"],
        },
        {
            "title": "Web Development",
            "skills_label": "Languages & Frameworks",
            "software_label": "Tools & Workflow",
            "skills": [
                "HTML",
                "CSS",
                "JavaScript",
                "Python",
                "Django",
                "Bootstrap",
            ],
            "software": ["Visual Studio Code", "Django Admin"],
        },
    ]
    certifications = [
        "Python — Techpile Technology Pvt. Ltd.",
        "AI Skills — EY & Microsoft",
    ]
    education = [
        {
            "title": "Diploma in Computer Science & Engineering",
            "institution": "Government Polytechnic Bighapur, Unnao",
            "years": "Aug 2023 – Jul 2026",
        },
        {
            "title": "Certificate in Computer Operator & Programming Assistant (COPA)",
            "institution": "Government Industrial Training Institute Bighapur, Unnao",
            "years": "Aug 2022 – Jul 2023",
        },
        {
            "title": "Intermediate (10+2)",
            "institution": "Janak Dulare Vidya Mandir Inter College, Osiyan Unnao",
            "years": "Apr 2021 – Jun 2022",
        },
        {
            "title": "High School (10th)",
            "institution": "Janak Dulare Vidya Mandir Inter College, Osiyan Unnao",
            "years": "Apr 2019 – Jun 2020",
        },
    ]
    return render(
        request,
        "core/home.html",
        {
            "services": services,
            "capabilities": capabilities,
            "graphic_design_projects": graphic_design_projects,
            "client_graphic_projects": client_graphic_projects,
            "personal_graphic_projects": personal_graphic_projects,
            "web_development_projects": web_development_projects,
            "reviews": reviews,
            "comparison": comparison,
            "inquiry_form": inquiry_form,
            "faqs": faqs,
            "total_projects": len(projects),
            "process": process,
            "skill_groups": skill_groups,
            "certifications": certifications,
            "education": education,
            "phone": "+91 8081146683",
            "email": "adityapatelcse16@gmail.com",
            "location": "Lucknow, Uttar Pradesh, India",
            "resume_available": (
                Path(settings.BASE_DIR) / "static" / "files" / "resume.pdf"
            ).is_file(),
        },
    )


@require_POST
def track_event(request):
    event_type = (request.POST.get("event_type") or "").strip()
    if event_type not in TRACKABLE_EVENTS:
        return HttpResponseBadRequest("Invalid event type")

    if not _should_track(request):
        return HttpResponse(status=204)

    project = None
    label = (request.POST.get("label") or "").strip()[:140]
    raw_project_id = (request.POST.get("project_id") or "").strip()

    if event_type == AnalyticsEvent.EventType.PROJECT_CLICK and raw_project_id:
        try:
            project = Project.objects.filter(pk=int(raw_project_id)).first()
            if project and not label:
                label = project.title
        except (TypeError, ValueError):
            project = None

    AnalyticsEvent.objects.create(
        event_type=event_type,
        project=project,
        label=label,
    )
    return HttpResponse(status=204)


@require_POST
def submit_inquiry(request):
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    form = InquiryForm(request.POST)

    # Honeypot triggered -> pretend success without storing spam
    if request.POST.get("website", "").strip():
        if is_ajax:
            return JsonResponse({"ok": True, "message": "Thank you! Your message has been sent."})
        return redirect("home")

    if form.is_valid():
        inquiry = form.save()
        if _should_track(request):
            AnalyticsEvent.objects.create(
                event_type=AnalyticsEvent.EventType.CONTACT_CLICK,
                label="Inquiry Form",
            )
        if is_ajax:
            return JsonResponse(
                {
                    "ok": True,
                    "message": f"Thanks, {inquiry.name}! Your brief is saved — I'll get back to you soon.",
                }
            )
        return redirect("/#contact")

    if is_ajax:
        errors = {field: [str(err) for err in errs] for field, errs in form.errors.items()}
        return JsonResponse(
            {
                "ok": False,
                "message": "Please check the highlighted fields and try again.",
                "errors": errors,
            },
            status=400,
        )
    return redirect("/#contact")
