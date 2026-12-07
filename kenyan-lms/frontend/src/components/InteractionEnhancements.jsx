import { useEffect, useState } from "react";
import { ArrowUp } from "lucide-react";
import "./interaction-enhancements.css";

const REVEAL_SELECTOR = [
  ".public-home main > section",
  ".public-page main > section",
  ".workspace-card",
  ".resource-card",
  ".book-card",
  ".stat-card",
  ".capability-card",
  ".trust-item",
  ".journey-card",
  ".routine-card",
  ".accessibility-card",
  ".app-main > .panel",
  ".portal-main > .panel",
].join(",");

const HEADER_SELECTOR = ".public-topbar, .admin-topbar, .portal-header";
const MAGNETIC_SELECTOR = "[data-magnetic], .public-nav-cta, .public-hero .button-link, .public-support .button-link";
const TILT_SELECTOR = "[data-tilt], .workspace-card, .resource-card, .book-card";
const SPOTLIGHT_SELECTOR = ".public-hero, .public-support, .public-footer, .public-auth-main";

const prefersReducedMotion = () =>
  Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)").matches);

export default function InteractionEnhancements() {
  const [showBackToTop, setShowBackToTop] = useState(false);

  useEffect(() => {
    const reducedMotion = prefersReducedMotion();
    const finePointer = Boolean(window.matchMedia?.("(hover: hover) and (pointer: fine)").matches);
    let revealObserver = null;

    const applyReveal = (root) => {
      if (!(root instanceof Element || root instanceof Document)) return;
      const elements = [];
      if (root instanceof Element && root.matches(REVEAL_SELECTOR)) elements.push(root);
      elements.push(...root.querySelectorAll(REVEAL_SELECTOR));
      elements.forEach((element) => {
        if (element.dataset.motionReveal === "true") return;
        element.dataset.motionReveal = "true";
        element.classList.add("motion-reveal");
        if (!revealObserver) element.dataset.motionVisible = "true";
        else revealObserver.observe(element);
      });
    };

    if (!reducedMotion && "IntersectionObserver" in window) {
      revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.dataset.motionVisible = "true";
          revealObserver?.unobserve(entry.target);
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -36px 0px" });
    }

    applyReveal(document);
    const mutationObserver = new MutationObserver((records) => {
      records.forEach((record) => record.addedNodes.forEach((node) => {
        if (node.nodeType === Node.ELEMENT_NODE) applyReveal(node);
      }));
    });
    mutationObserver.observe(document.body, { childList: true, subtree: true });

    const updateScrollState = () => {
      const compact = window.scrollY > 24;
      document.querySelectorAll(HEADER_SELECTOR).forEach((header) => {
        header.classList.toggle("is-compact", compact);
      });
      setShowBackToTop(window.scrollY > 520);
    };
    updateScrollState();
    window.addEventListener("scroll", updateScrollState, { passive: true });

    const onPointerMove = (event) => {
      if (!finePointer || reducedMotion || event.pointerType === "touch") return;
      const target = event.target;
      const magnetic = target.closest?.(MAGNETIC_SELECTOR);
      const tilt = target.closest?.(TILT_SELECTOR);
      const spotlight = target.closest?.(SPOTLIGHT_SELECTOR);

      if (magnetic && !magnetic.matches(":disabled")) {
        const rect = magnetic.getBoundingClientRect();
        const x = (event.clientX - (rect.left + rect.width / 2)) * 0.12;
        const y = (event.clientY - (rect.top + rect.height / 2)) * 0.12;
        magnetic.classList.add("interaction-magnetic");
        magnetic.style.setProperty("--magnetic-x", `${Math.max(-6, Math.min(6, x))}px`);
        magnetic.style.setProperty("--magnetic-y", `${Math.max(-6, Math.min(6, y))}px`);
      }

      if (tilt && !target.closest?.("input, button, a, select, textarea")) {
        const rect = tilt.getBoundingClientRect();
        const x = (event.clientY - rect.top) / Math.max(rect.height, 1) - 0.5;
        const y = (event.clientX - rect.left) / Math.max(rect.width, 1) - 0.5;
        tilt.classList.add("interaction-tilt");
        tilt.style.setProperty("--tilt-x", `${Math.max(-3, Math.min(3, -x * 5))}deg`);
        tilt.style.setProperty("--tilt-y", `${Math.max(-3, Math.min(3, y * 5))}deg`);
      }

      if (spotlight) {
        const rect = spotlight.getBoundingClientRect();
        spotlight.classList.add("interaction-spotlight");
        spotlight.style.setProperty("--spotlight-x", `${event.clientX - rect.left}px`);
        spotlight.style.setProperty("--spotlight-y", `${event.clientY - rect.top}px`);
      }
    };

    const onPointerOut = (event) => {
      if (!finePointer) return;
      const next = event.relatedTarget;
      const effects = [
        [event.target.closest?.(MAGNETIC_SELECTOR), "interaction-magnetic", ["--magnetic-x", "--magnetic-y"]],
        [event.target.closest?.(TILT_SELECTOR), "interaction-tilt", ["--tilt-x", "--tilt-y"]],
        [event.target.closest?.(SPOTLIGHT_SELECTOR), "interaction-spotlight", []],
      ];
      effects.forEach(([element, className, properties]) => {
        if (!element || (next && element.contains(next))) return;
        element.classList.remove(className);
        properties.forEach((property) => element.style.removeProperty(property));
      });
    };

    if (finePointer && !reducedMotion) {
      document.addEventListener("pointermove", onPointerMove, { passive: true });
      document.addEventListener("pointerout", onPointerOut, { passive: true });
    }

    return () => {
      window.removeEventListener("scroll", updateScrollState);
      document.removeEventListener("pointermove", onPointerMove);
      document.removeEventListener("pointerout", onPointerOut);
      mutationObserver.disconnect();
      revealObserver?.disconnect();
      document.querySelectorAll(`${HEADER_SELECTOR}.is-compact`).forEach((header) => {
        header.classList.remove("is-compact");
      });
    };
  }, []);

  return (
    <button
      type="button"
      className={`interaction-back-to-top${showBackToTop ? " is-visible" : ""}`}
      aria-label="Back to top"
      title="Back to top"
      onClick={() => window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? "auto" : "smooth" })}
      tabIndex={showBackToTop ? 0 : -1}
      aria-hidden={!showBackToTop}
    >
      <ArrowUp size={19} strokeWidth={2} aria-hidden="true" />
    </button>
  );
}
