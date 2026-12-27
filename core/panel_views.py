from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import BeforeAfterForm, PanelLoginForm, ProjectForm, ReviewForm
from .models import AnalyticsEvent, BeforeAfterShowcase, Inquiry, Project, Review


def _unread_messages_count():
    return Inquiry.objects.filter(is_read=False).count()


def _is_owner(user):
    return user.is_authenticated and user.is_superuser


owner_required = user_passes_test(_is_owner, login_url="panel_login")


def panel_login(request):
    if _is_owner(request.user):
        return redirect("panel_dashboard")

    form = PanelLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        next_url = request.POST.get("next") or request.GET.get("next") or ""
        if next_url and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect("panel_dashboard")

    return render(
        request,
        "panel/login.html",
        {
            "form": form,
            "next": request.POST.get("next") or request.GET.get("next") or "",
        },
    )


@require_POST
def panel_logout(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("panel_login")


@owner_required
def panel_dashboard(request):
    projects = list(Project.objects.all())
    graphic_count = sum(
        1 for p in projects if p.project_type == Project.ProjectType.GRAPHIC_DESIGN
    )
    web_count = sum(
        1 for p in projects if p.project_type == Project.ProjectType.WEB_DEVELOPMENT
    )
    hosted_count = sum(1 for p in projects if p.project_url)
    total_visits = AnalyticsEvent.objects.filter(
        event_type=AnalyticsEvent.EventType.PAGE_VIEW
    ).count()
    reviews_count = Review.objects.count()
    unread_count = _unread_messages_count()

    return render(
        request,
        "panel/dashboard.html",
        {
            "active_nav": "projects",
            "projects": projects,
            "total_count": len(projects),
            "graphic_count": graphic_count,
            "web_count": web_count,
            "hosted_count": hosted_count,
            "total_visits": total_visits,
            "reviews_count": reviews_count,
            "unread_count": unread_count,
        },
    )


@owner_required
def panel_analytics(request):
    now = timezone.now()
    last_7_days = now - timedelta(days=7)
    last_30_days = now - timedelta(days=30)

    events = AnalyticsEvent.objects.all()

    total_visits = events.filter(event_type=AnalyticsEvent.EventType.PAGE_VIEW).count()
    visits_7d = events.filter(
        event_type=AnalyticsEvent.EventType.PAGE_VIEW,
        created_at__gte=last_7_days,
    ).count()
    visits_30d = events.filter(
        event_type=AnalyticsEvent.EventType.PAGE_VIEW,
        created_at__gte=last_30_days,
    ).count()
    total_project_clicks = events.filter(
        event_type=AnalyticsEvent.EventType.PROJECT_CLICK
    ).count()
    total_resume_opens = events.filter(
        event_type=AnalyticsEvent.EventType.RESUME_OPEN
    ).count()
    total_contact_clicks = events.filter(
        event_type=AnalyticsEvent.EventType.CONTACT_CLICK
    ).count()

    # 14-day daily visits series
    today = timezone.localdate()
    start_day = today - timedelta(days=13)
    raw_daily = (
        events.filter(
            event_type=AnalyticsEvent.EventType.PAGE_VIEW,
            created_at__date__gte=start_day,
        )
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("id"))
    )
    daily_map = {row["day"]: row["count"] for row in raw_daily}
    daily_series = []
    max_daily = max(daily_map.values(), default=0)
    for offset in range(14):
        day = start_day + timedelta(days=offset)
        count = daily_map.get(day, 0)
        pct = round((count / max_daily) * 100) if max_daily > 0 else 0
        daily_series.append(
            {
                "date_label": day.strftime("%d %b"),
                "short_label": day.strftime("%d"),
                "count": count,
                "pct": pct,
                "is_today": day == today,
            }
        )

    # Most-clicked projects leaderboard
    all_projects = list(Project.objects.all())
    project_click_rows = (
        events.filter(
            event_type=AnalyticsEvent.EventType.PROJECT_CLICK,
            project__isnull=False,
        )
        .values("project_id")
        .annotate(clicks=Count("id"))
    )
    click_map = {row["project_id"]: row["clicks"] for row in project_click_rows}
    projects_by_clicks = sorted(
        [
            {
                "project": p,
                "clicks": click_map.get(p.id, 0),
            }
            for p in all_projects
        ],
        key=lambda item: (-item["clicks"], item["project"].display_order, item["project"].id),
    )
    max_project_clicks = max((item["clicks"] for item in projects_by_clicks), default=0)
    for item in projects_by_clicks:
        item["pct"] = (
            round((item["clicks"] / max_project_clicks) * 100)
            if max_project_clicks > 0
            else 0
        )

    # Contact channels breakdown
    channel_rows = (
        events.filter(event_type=AnalyticsEvent.EventType.CONTACT_CLICK)
        .values("label")
        .annotate(count=Count("id"))
        .order_by("-count", "label")
    )
    contact_channels = []
    max_channel = max((row["count"] for row in channel_rows), default=0)
    for row in channel_rows:
        name = row["label"] or "Other"
        contact_channels.append(
            {
                "name": name,
                "count": row["count"],
                "pct": round((row["count"] / max_channel) * 100) if max_channel > 0 else 0,
            }
        )

    recent_events = events.select_related("project")[:15]

    return render(
        request,
        "panel/analytics.html",
        {
            "active_nav": "analytics",
            "unread_count": _unread_messages_count(),
            "total_visits": total_visits,
            "visits_7d": visits_7d,
            "visits_30d": visits_30d,
            "total_project_clicks": total_project_clicks,
            "total_resume_opens": total_resume_opens,
            "total_contact_clicks": total_contact_clicks,
            "daily_series": daily_series,
            "projects_by_clicks": projects_by_clicks,
            "top_project": projects_by_clicks[0] if projects_by_clicks and projects_by_clicks[0]["clicks"] > 0 else None,
            "contact_channels": contact_channels,
            "recent_events": recent_events,
        },
    )


@owner_required
@require_POST
def panel_analytics_reset(request):
    deleted_count, _ = AnalyticsEvent.objects.all().delete()
    messages.success(request, f"Analytics reset ({deleted_count} events cleared).")
    return redirect("panel_analytics")


@owner_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save()
            messages.success(request, f'Project "{project.title}" added successfully.')
            return redirect("panel_dashboard")
    else:
        next_order = (
            Project.objects.order_by("-display_order").values_list("display_order", flat=True).first()
        )
        form = ProjectForm(initial={"display_order": (next_order + 1) if next_order is not None else 1})

    return render(
        request,
        "panel/project_form.html",
        {
            "active_nav": "projects",
            "form": form,
            "is_edit": False,
            "cancel_url": reverse("panel_dashboard"),
        },
    )


@owner_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        project = form.save()
        messages.success(request, f'Project "{project.title}" updated.')
        return redirect("panel_dashboard")

    return render(
        request,
        "panel/project_form.html",
        {
            "active_nav": "projects",
            "form": form,
            "project": project,
            "is_edit": True,
            "cancel_url": reverse("panel_dashboard"),
        },
    )


@owner_required
@require_POST
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    title = project.title
    project.delete()
    messages.success(request, f'Project "{title}" deleted.')
    return redirect("panel_dashboard")


@owner_required
def panel_reviews(request):
    reviews = list(Review.objects.all())
    visible_count = sum(1 for r in reviews if r.is_visible)
    return render(
        request,
        "panel/reviews.html",
        {
            "active_nav": "reviews",
            "unread_count": _unread_messages_count(),
            "reviews": reviews,
            "total_reviews": len(reviews),
            "visible_reviews": visible_count,
        },
    )


@owner_required
def review_create(request):
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save()
            messages.success(request, f'Review from "{review.client_name}" added.')
            return redirect("panel_reviews")
    else:
        next_order = (
            Review.objects.order_by("-display_order").values_list("display_order", flat=True).first()
        )
        form = ReviewForm(initial={"display_order": (next_order + 1) if next_order is not None else 1})

    return render(
        request,
        "panel/review_form.html",
        {
            "active_nav": "reviews",
            "form": form,
            "is_edit": False,
            "cancel_url": reverse("panel_reviews"),
        },
    )


@owner_required
def review_edit(request, pk):
    review = get_object_or_404(Review, pk=pk)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == "POST" and form.is_valid():
        review = form.save()
        messages.success(request, f'Review from "{review.client_name}" updated.')
        return redirect("panel_reviews")

    return render(
        request,
        "panel/review_form.html",
        {
            "active_nav": "reviews",
            "form": form,
            "review": review,
            "is_edit": True,
            "cancel_url": reverse("panel_reviews"),
        },
    )


@owner_required
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk)
    name = review.client_name
    review.delete()
    messages.success(request, f'Review from "{name}" deleted.')
    return redirect("panel_reviews")


@owner_required
def panel_messages(request):
    inquiries = list(Inquiry.objects.all())
    unread_count = sum(1 for item in inquiries if not item.is_read)
    return render(
        request,
        "panel/messages.html",
        {
            "active_nav": "messages",
            "inquiries": inquiries,
            "total_messages": len(inquiries),
            "unread_count": unread_count,
        },
    )


@owner_required
@require_POST
def message_toggle_read(request, pk):
    inquiry = get_object_or_404(Inquiry, pk=pk)
    inquiry.is_read = not inquiry.is_read
    inquiry.save(update_fields=["is_read"])
    state = "read" if inquiry.is_read else "unread"
    messages.success(request, f'Marked message from "{inquiry.name}" as {state}.')
    return redirect("panel_messages")


@owner_required
@require_POST
def message_delete(request, pk):
    inquiry = get_object_or_404(Inquiry, pk=pk)
    name = inquiry.name
    inquiry.delete()
    messages.success(request, f'Message from "{name}" deleted.')
    return redirect("panel_messages")


@owner_required
def panel_before_after(request):
    showcase = BeforeAfterShowcase.objects.first()
    form = BeforeAfterForm(request.POST or None, instance=showcase)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, f'Before / After showcase "{saved.title}" saved.')
        return redirect("panel_before_after")

    return render(
        request,
        "panel/before_after.html",
        {
            "active_nav": "projects",
            "unread_count": _unread_messages_count(),
            "form": form,
            "showcase": showcase,
        },
    )
