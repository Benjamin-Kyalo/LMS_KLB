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

const prefersReducedMotion = () =>
  Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)").matches);

export default function InteractionEnhancements() {
  const [showBackToTop, setShowBackToTop] = useState(false);

  useEffect(() => {
    const reducedMotion = prefersReducedMotion();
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
      }, { threshold: 0, rootMargin: "0px 0px -36px 0px" });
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

    return () => {
      window.removeEventListener("scroll", updateScrollState);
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
