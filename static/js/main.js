(() => {
    "use strict";

    document.documentElement.classList.add("js-ready");

    // Brand monogram intro curtain (once per session, safe fallback)
    const introCurtain = document.getElementById("intro-curtain");
    if (introCurtain && document.documentElement.classList.contains("intro-active")) {
        try {
            window.sessionStorage.setItem("ap-intro-seen", "1");
        } catch {
            // Ignore storage restrictions
        }

        const finishIntro = () => {
            introCurtain.classList.add("is-leaving");
            window.setTimeout(() => {
                document.documentElement.classList.remove("intro-active");
                if (introCurtain.parentNode) {
                    introCurtain.parentNode.removeChild(introCurtain);
                }
            }, 680);
        };

        window.setTimeout(finishIntro, 760);
    } else if (introCurtain && introCurtain.parentNode) {
        introCurtain.parentNode.removeChild(introCurtain);
    }

    const topbar = document.getElementById("topbar");
    const progressBar = document.querySelector(".scroll-progress");
    const navToggle = document.querySelector(".nav-toggle");
    const navLinks = document.getElementById("primary-nav");
    const navAnchors = Array.from(document.querySelectorAll('.nav-links a[href^="#"]'));
    const sections = navAnchors
        .map((link) => document.querySelector(link.getAttribute("href")))
        .filter(Boolean);

    // Header scroll state + progress hairline
    const updateScrollUI = () => {
        const scrollTop = window.scrollY || document.documentElement.scrollTop;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docHeight > 0 ? Math.min(100, (scrollTop / docHeight) * 100) : 0;

        if (topbar) {
            topbar.classList.toggle("is-scrolled", scrollTop > 24);
        }
        if (progressBar) {
            progressBar.style.width = `${pct}%`;
        }
    };

    window.addEventListener("scroll", updateScrollUI, { passive: true });
    updateScrollUI();

    // Mobile drawer menu
    if (navToggle && navLinks) {
        const closeMenu = () => {
            navToggle.setAttribute("aria-expanded", "false");
            navLinks.classList.remove("is-open");
        };

        navToggle.addEventListener("click", () => {
            const expanded = navToggle.getAttribute("aria-expanded") === "true";
            navToggle.setAttribute("aria-expanded", String(!expanded));
            navLinks.classList.toggle("is-open", !expanded);
        });

        navLinks.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", closeMenu);
        });

        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && navLinks.classList.contains("is-open")) {
                closeMenu();
                navToggle.focus();
            }
        });
    }

    // Active section highlight
    if ("IntersectionObserver" in window && sections.length > 0) {
        const sectionObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    const id = entry.target.getAttribute("id");
                    navAnchors.forEach((anchor) => {
                        anchor.classList.toggle("is-active", anchor.getAttribute("href") === `#${id}`);
                    });
                });
            },
            { rootMargin: "-35% 0px -55% 0px", threshold: 0 }
        );

        sections.forEach((section) => sectionObserver.observe(section));
    }

    // Scroll reveal animations with graceful grid staggering
    const staggerGroups = document.querySelectorAll(".service-grid, .project-grid, .process-grid, .reviews-grid");
    staggerGroups.forEach((group) => {
        group.querySelectorAll("[data-reveal]").forEach((el, index) => {
            el.style.setProperty("--reveal-delay", `${Math.min(index * 85, 340)}ms`);
        });
    });

    const revealItems = document.querySelectorAll("[data-reveal]");
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
        revealItems.forEach((el) => el.classList.add("is-visible"));
    } else {
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                });
            },
            { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
        );

        revealItems.forEach((el) => revealObserver.observe(el));
    }

    // Portfolio category filtering
    const filterButtons = document.querySelectorAll(".filter-btn");
    const projectCategories = document.querySelectorAll(".project-category");

    filterButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const target = button.dataset.filter;

            filterButtons.forEach((btn) => {
                const active = btn === button;
                btn.classList.toggle("is-active", active);
                btn.setAttribute("aria-selected", String(active));
            });

            projectCategories.forEach((category) => {
                const show = target === "all" || category.dataset.category === target;
                const wasHidden = category.classList.contains("is-filtered-out");
                category.classList.toggle("is-filtered-out", !show);
                if (show) {
                    category.querySelectorAll("[data-reveal]").forEach((el) => el.classList.add("is-visible"));
                    if (wasHidden || target !== "all") {
                        category.classList.remove("is-entering");
                        void category.offsetWidth;
                        category.classList.add("is-entering");
                    }
                }
            });
        });
    });

    // Project viewer modal
    const modal = document.getElementById("project-modal");
    if (modal) {
        const modalImg = document.getElementById("modal-image");
        const modalTitle = document.getElementById("modal-title");
        const modalCategory = document.getElementById("modal-category");
        const modalOpenLink = document.getElementById("modal-open-link");
        let lastFocusedElement = null;

        const openModal = (trigger) => {
            lastFocusedElement = trigger;
            const imageUrl = trigger.dataset.image || trigger.getAttribute("href") || "";
            modalImg.src = imageUrl;
            modalImg.alt = trigger.dataset.alt || trigger.dataset.title || "";
            modalTitle.textContent = trigger.dataset.title || "";
            modalCategory.textContent = trigger.dataset.category || "";
            if (modalOpenLink) {
                modalOpenLink.href = imageUrl;
            }

            modal.hidden = false;
            document.body.classList.add("modal-open");
            const closeBtn = modal.querySelector(".modal-close");
            if (closeBtn) closeBtn.focus();
        };

        const closeModal = () => {
            if (modal.hidden) return;
            modal.hidden = true;
            document.body.classList.remove("modal-open");
            if (lastFocusedElement && typeof lastFocusedElement.focus === "function") {
                lastFocusedElement.focus();
            }
        };

        document.querySelectorAll('[data-modal-trigger="true"]').forEach((card) => {
            card.addEventListener("click", (event) => {
                event.preventDefault();
                openModal(card);
            });
        });

        modal.querySelectorAll("[data-modal-close]").forEach((el) => {
            el.addEventListener("click", closeModal);
        });

        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && !modal.hidden) {
                closeModal();
            }
        });
    }

    // Start a project dropdown (Email + WhatsApp)
    const projectMenu = document.getElementById("start-project-menu");
    if (projectMenu) {
        const trigger = projectMenu.querySelector(".start-project-trigger");
        const dropdown = projectMenu.querySelector(".start-project-dropdown");

        if (trigger && dropdown) {
            const setOpen = (open) => {
                trigger.setAttribute("aria-expanded", String(open));
                dropdown.hidden = !open;
            };

            trigger.addEventListener("click", (event) => {
                event.stopPropagation();
                setOpen(dropdown.hidden);
            });

            dropdown.querySelectorAll("a").forEach((link) => {
                link.addEventListener("click", () => {
                    window.setTimeout(() => setOpen(false), 150);
                });
            });

            document.addEventListener("click", (event) => {
                if (!dropdown.hidden && !projectMenu.contains(event.target)) {
                    setOpen(false);
                }
            });

            document.addEventListener("keydown", (event) => {
                if (event.key === "Escape" && !dropdown.hidden) {
                    setOpen(false);
                    trigger.focus();
                }
            });
        }
    }

    // Privacy-friendly click analytics (no cookies, CSRF-protected)
    const trackMetaUrl = document.querySelector('meta[name="track-url"]');
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const trackUrl = trackMetaUrl ? trackMetaUrl.getAttribute("content") : "";
    const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

    const sendTrackEvent = (eventType, projectId, label) => {
        if (!trackUrl || !eventType) return;
        const payload = new FormData();
        payload.append("event_type", eventType);
        if (projectId) payload.append("project_id", projectId);
        if (label) payload.append("label", label);
        if (csrfToken) payload.append("csrfmiddlewaretoken", csrfToken);

        try {
            if (navigator.sendBeacon) {
                navigator.sendBeacon(trackUrl, payload);
                return;
            }
        } catch {
            // Fall through to fetch
        }

        fetch(trackUrl, {
            method: "POST",
            body: payload,
            keepalive: true,
            credentials: "same-origin",
        }).catch(() => {});
    };

    document.querySelectorAll("[data-track-event]").forEach((el) => {
        el.addEventListener("click", () => {
            sendTrackEvent(
                el.dataset.trackEvent,
                el.dataset.projectId || "",
                el.dataset.trackLabel || ""
            );
        });
    });

    // Dark Studio / Warm Editorial Ivory theme toggle
    const themeToggle = document.getElementById("theme-toggle");
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    const applyThemeMeta = (isLight) => {
        if (themeToggle) {
            themeToggle.setAttribute(
                "aria-label",
                isLight ? "Switch to dark theme" : "Switch to light theme"
            );
            themeToggle.setAttribute(
                "title",
                isLight ? "Switch to dark mode" : "Switch to light mode"
            );
        }
        if (themeMeta) {
            themeMeta.setAttribute("content", isLight ? "#f6efe6" : "#120607");
        }
    };

    applyThemeMeta(document.documentElement.getAttribute("data-theme") === "light");

    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            const isLight = document.documentElement.getAttribute("data-theme") === "light";
            const next = isLight ? "dark" : "light";
            if (next === "light") {
                document.documentElement.setAttribute("data-theme", "light");
            } else {
                document.documentElement.removeAttribute("data-theme");
            }
            try {
                window.localStorage.setItem("ap-theme", next);
            } catch {
                // Ignore storage restrictions
            }
            applyThemeMeta(next === "light");
        });
    }

    // Live Lucknow time (IST) in footer
    const clockEl = document.getElementById("ist-clock");
    if (clockEl) {
        const formatIST = () => {
            try {
                const now = new Date();
                const formatted = new Intl.DateTimeFormat("en-IN", {
                    timeZone: "Asia/Kolkata",
                    hour: "2-digit",
                    minute: "2-digit",
                    hour12: true,
                }).format(now);
                clockEl.textContent = `${formatted.toUpperCase()} IST`;
            } catch {
                clockEl.textContent = "IST";
            }
        };
        formatIST();
        window.setInterval(formatIST, 30000);
    }

    // Smooth interactive custom cursor (desktop fine pointer only)
    const cursor = document.getElementById("custom-cursor");
    const cursorLabel = document.getElementById("custom-cursor-label");
    const finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

    if (cursor && cursorLabel && finePointer && !prefersReducedMotion) {
        let targetX = -100;
        let targetY = -100;
        let currentX = -100;
        let currentY = -100;
        let started = false;
        let rafId = null;

        const renderCursor = () => {
            currentX += (targetX - currentX) * 0.22;
            currentY += (targetY - currentY) * 0.22;
            cursor.style.transform = `translate3d(${currentX.toFixed(1)}px, ${currentY.toFixed(1)}px, 0) translate(-50%, -50%)`;
            if (Math.abs(targetX - currentX) > 0.1 || Math.abs(targetY - currentY) > 0.1) {
                rafId = window.requestAnimationFrame(renderCursor);
            } else {
                rafId = null;
            }
        };

        const queueCursor = () => {
            if (!rafId) {
                rafId = window.requestAnimationFrame(renderCursor);
            }
        };

        window.addEventListener(
            "mousemove",
            (event) => {
                targetX = event.clientX;
                targetY = event.clientY;
                if (!started) {
                    currentX = targetX;
                    currentY = targetY;
                    started = true;
                }
                cursor.classList.add("is-visible");
                queueCursor();
            },
            { passive: true }
        );

        document.addEventListener("mouseleave", () => {
            cursor.classList.remove("is-visible", "is-hovering", "is-project");
        });

        document.addEventListener("mouseover", (event) => {
            const projectCard = event.target.closest("a.project-card");
            if (projectCard) {
                const isLive = projectCard.dataset.modalTrigger !== "true";
                cursorLabel.textContent = isLive ? "OPEN ↗" : "VIEW ↗";
                cursor.classList.add("is-project");
                cursor.classList.remove("is-hovering");
                return;
            }
            const interactive = event.target.closest("a, button, [role='tab']");
            if (interactive) {
                cursor.classList.add("is-hovering");
                cursor.classList.remove("is-project");
                return;
            }
            cursor.classList.remove("is-hovering", "is-project");
        });
    }

    // Subtle FAQ accordion (smooth single-open editorial rhythm)
    const faqTriggers = document.querySelectorAll(".faq-trigger");
    faqTriggers.forEach((trigger) => {
        trigger.addEventListener("click", () => {
            const panelId = trigger.getAttribute("aria-controls");
            const panel = panelId ? document.getElementById(panelId) : null;
            if (!panel) return;
            const willOpen = trigger.getAttribute("aria-expanded") !== "true";

            faqTriggers.forEach((other) => {
                if (other === trigger) return;
                const otherId = other.getAttribute("aria-controls");
                const otherPanel = otherId ? document.getElementById(otherId) : null;
                other.setAttribute("aria-expanded", "false");
                if (otherPanel) otherPanel.hidden = true;
            });

            trigger.setAttribute("aria-expanded", String(willOpen));
            panel.hidden = !willOpen;
        });
    });

    // Subtle magnetic hover on hero primary button & availability stamp (desktop only)
    if (finePointer && !prefersReducedMotion) {
        const magnetics = document.querySelectorAll(".btn--primary, .availability-stamp, .nav-cta");
        magnetics.forEach((el) => {
            const strength = el.classList.contains("availability-stamp") ? 0.22 : 0.14;
            el.addEventListener("mousemove", (event) => {
                const rect = el.getBoundingClientRect();
                const dx = (event.clientX - (rect.left + rect.width / 2)) * strength;
                const dy = (event.clientY - (rect.top + rect.height / 2)) * strength;
                el.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
            });
            el.addEventListener("mouseleave", () => {
                el.style.transform = "";
            });
        });

        // Subtle scroll-linked parallax on hero watermark & portrait
        const bgType = document.querySelector(".hero-bg-type");
        const portraitFrame = document.querySelector(".portrait-frame");
        if (bgType || portraitFrame) {
            let parallaxRaf = null;
            const updateParallax = () => {
                const y = window.scrollY || 0;
                if (y < window.innerHeight * 1.4) {
                    if (bgType) {
                        bgType.style.transform = `translateX(-50%) translate3d(0, ${(y * 0.18).toFixed(1)}px, 0)`;
                    }
                    if (portraitFrame) {
                        portraitFrame.style.transform = `translate3d(0, ${(y * 0.06).toFixed(1)}px, 0)`;
                    }
                }
                parallaxRaf = null;
            };
            window.addEventListener(
                "scroll",
                () => {
                    if (!parallaxRaf) {
                        parallaxRaf = window.requestAnimationFrame(updateParallax);
                    }
                },
                { passive: true }
            );
        }

        // Ambient copper spotlight inside Hero
        const heroSection = document.getElementById("home");
        if (heroSection) {
            heroSection.addEventListener(
                "mousemove",
                (event) => {
                    const rect = heroSection.getBoundingClientRect();
                    const x = (((event.clientX - rect.left) / rect.width) * 100).toFixed(2);
                    const y = (((event.clientY - rect.top) / rect.height) * 100).toFixed(2);
                    heroSection.style.setProperty("--hero-mx", `${x}%`);
                    heroSection.style.setProperty("--hero-my", `${y}%`);
                },
                { passive: true }
            );
        }

        // Specular foil sheen tracking on cards
        document.querySelectorAll(".project-card, .review-card, .service-card").forEach((card) => {
            card.addEventListener(
                "mousemove",
                (event) => {
                    const rect = card.getBoundingClientRect();
                    const x = (event.clientX - rect.left).toFixed(1);
                    const y = (event.clientY - rect.top).toFixed(1);
                    card.style.setProperty("--card-mx", `${x}px`);
                    card.style.setProperty("--card-my", `${y}px`);
                },
                { passive: true }
            );
        });

        // Tactile 3D perspective tilt on arched hero portrait
        const tiltInner = document.querySelector(".portrait-inner");
        const tiltHost = document.querySelector(".portrait-frame");
        if (tiltInner && tiltHost) {
            tiltHost.addEventListener(
                "mousemove",
                (event) => {
                    const rect = tiltHost.getBoundingClientRect();
                    const px = (event.clientX - rect.left) / rect.width - 0.5;
                    const py = (event.clientY - rect.top) / rect.height - 0.5;
                    const rotY = (px * 8).toFixed(2);
                    const rotX = (-py * 8).toFixed(2);
                    tiltInner.style.transform = `rotateX(${rotX}deg) rotateY(${rotY}deg)`;
                },
                { passive: true }
            );
            tiltHost.addEventListener("mouseleave", () => {
                tiltInner.style.transform = "";
            });
        }
    }

    // Minimal editorial chapter rail scroll-spy
    const railLinks = Array.from(document.querySelectorAll("#chapter-rail a[href^='#']"));
    if (railLinks.length > 0 && "IntersectionObserver" in window) {
        const railTargets = railLinks
            .map((link) => document.querySelector(link.getAttribute("href")))
            .filter(Boolean);

        const railObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    const id = entry.target.getAttribute("id");
                    railLinks.forEach((link) => {
                        link.classList.toggle("is-active", link.getAttribute("href") === `#${id}`);
                    });
                });
            },
            { rootMargin: "-40% 0px -50% 0px", threshold: 0 }
        );

        railTargets.forEach((target) => railObserver.observe(target));
    }

    // Interactive Before / After Retouch Slider
    const compareStage = document.getElementById("compare-stage");
    const compareRange = document.getElementById("compare-range");
    if (compareStage && compareRange) {
        const updateSplit = () => {
            compareStage.style.setProperty("--split", `${compareRange.value}%`);
        };
        compareRange.addEventListener("input", updateSplit);
        compareRange.addEventListener("change", updateSplit);
        updateSplit();

        // Subtle one-time demo sweep when scrolled into view so visitors notice it's draggable
        if (!prefersReducedMotion && "IntersectionObserver" in window) {
            let userInteracted = false;
            compareRange.addEventListener("pointerdown", () => { userInteracted = true; }, { once: true });
            compareRange.addEventListener("keydown", () => { userInteracted = true; }, { once: true });

            const sweepObserver = new IntersectionObserver(
                (entries, obs) => {
                    entries.forEach((entry) => {
                        if (!entry.isIntersecting) return;
                        obs.disconnect();
                        if (userInteracted) return;

                        const startVal = 52;
                        const targetVal = 32;
                        const startTime = performance.now();
                        const duration = 1200;

                        const step = (now) => {
                            if (userInteracted) return;
                            const t = Math.min(1, (now - startTime) / duration);
                            const eased = Math.sin(t * Math.PI);
                            const val = startVal + (targetVal - startVal) * eased;
                            compareRange.value = val.toFixed(1);
                            compareStage.style.setProperty("--split", `${val.toFixed(1)}%`);
                            if (t < 1) {
                                window.requestAnimationFrame(step);
                            } else {
                                compareRange.value = String(startVal);
                                compareStage.style.setProperty("--split", `${startVal}%`);
                            }
                        };

                        window.setTimeout(() => window.requestAnimationFrame(step), 260);
                    });
                },
                { threshold: 0.45 }
            );
            sweepObserver.observe(compareStage);
        }
    }

    // Minimal floating back-to-top button
    const floatingTop = document.getElementById("floating-top");
    if (floatingTop) {
        const toggleTopBtn = () => {
            const show = (window.scrollY || document.documentElement.scrollTop) > 560;
            if (show) {
                floatingTop.hidden = false;
                window.requestAnimationFrame(() => floatingTop.classList.add("is-visible"));
            } else {
                floatingTop.classList.remove("is-visible");
                window.setTimeout(() => {
                    if (!floatingTop.classList.contains("is-visible")) {
                        floatingTop.hidden = true;
                    }
                }, 260);
            }
        };
        window.addEventListener("scroll", toggleTopBtn, { passive: true });
        toggleTopBtn();
        floatingTop.addEventListener("click", () => {
            window.scrollTo({ top: 0, behavior: prefersReducedMotion ? "auto" : "smooth" });
        });
    }

    // In-page AJAX submission for Project Inquiry Form
    const inquiryForm = document.getElementById("inquiry-form");
    if (inquiryForm) {
        const statusBox = document.getElementById("inquiry-status");
        const submitBtn = inquiryForm.querySelector(".inquiry-submit");
        const submitLabel = inquiryForm.querySelector(".submit-label");

        const clearErrors = () => {
            inquiryForm.querySelectorAll(".inquiry-error").forEach((el) => {
                el.textContent = "";
            });
            inquiryForm.querySelectorAll(".inquiry-field.has-error").forEach((el) => {
                el.classList.remove("has-error");
            });
        };

        const showStatus = (message, kind) => {
            if (!statusBox) return;
            statusBox.textContent = message;
            statusBox.className = `inquiry-status is-${kind}`;
            statusBox.hidden = false;
        };

        inquiryForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            clearErrors();
            if (statusBox) statusBox.hidden = true;

            if (submitBtn) submitBtn.disabled = true;
            if (submitLabel) submitLabel.textContent = "Sending...";

            try {
                const response = await fetch(inquiryForm.action, {
                    method: "POST",
                    body: new FormData(inquiryForm),
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                    credentials: "same-origin",
                });
                const data = await response.json();

                if (response.ok && data.ok) {
                    inquiryForm.reset();
                    showStatus(data.message || "Thank you! Your inquiry has been sent.", "success");
                } else {
                    if (data.errors) {
                        Object.entries(data.errors).forEach(([field, msgs]) => {
                            const errEl = inquiryForm.querySelector(`[data-error-for="${field}"]`);
                            if (errEl) {
                                errEl.textContent = msgs[0] || "Invalid value";
                                const wrap = errEl.closest(".inquiry-field");
                                if (wrap) wrap.classList.add("has-error");
                            }
                        });
                    }
                    showStatus(data.message || "Please check the fields and try again.", "error");
                }
            } catch {
                showStatus("Network error. Please try Email or WhatsApp instead.", "error");
            } finally {
                if (submitBtn) submitBtn.disabled = false;
                if (submitLabel) submitLabel.textContent = "Send inquiry";
            }
        });
    }
})();
