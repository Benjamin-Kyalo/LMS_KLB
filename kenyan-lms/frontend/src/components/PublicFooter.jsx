import { useId } from "react";
import { Link } from "react-router-dom";
import RollingLabel from "./RollingLabel";
import { useSiteContent } from "../context/SiteContentContext";
import { useSectionStyle } from "../styles/sectionStyles";

function safeHref(value) {
  const href = String(value || "");
  if (href.startsWith("/") && !href.startsWith("//")) return href;
  if (/^https:\/\//i.test(href)) return href;
  return "/";
}

function FooterLink({ item, className = "" }) {
  const href = safeHref(item?.href);
  const newTabHintId = useId();
  const { content } = useSiteContent();
  const opensNewTab = content.publicPages?.ui?.opensNewTab || "Opens in a new tab";
  if (/^https:\/\//i.test(href)) {
    return (
      <>
        <a
          href={href}
          className={className}
          target="_blank"
          rel="noopener noreferrer"
          aria-describedby={newTabHintId}
        >
          {item?.label}
        </a>
        <span id={newTabHintId} className="sr-only">{opensNewTab}</span>
      </>
    );
  }
  return <Link to={href} className={className}>{item?.label}</Link>;
}

function FooterColumn({ title, links = [] }) {
  if (!title) return null;
  return (
    <div className="public-footer-column">
      <h2>{title}</h2>
      <ul>
        {links.map((item, index) => (
          <li key={`${item?.href}-${index}`}><FooterLink item={item} /></li>
        ))}
      </ul>
    </div>
  );
}

export default function PublicFooter() {
  const { content } = useSiteContent();
  const footer = content.footer || {};
  const ui = content.publicPages?.ui || {};
  const sectionStyle = useSectionStyle("footer");
  const credit = footer.credit || {};
  const creditText = `${credit.prefix || ""}${credit.linkLabel || ""}${credit.suffix || ""}`.trim();
  const designCreditHintId = useId();
  const backToTop = () => {
    window.scrollTo({ top: 0, behavior: "auto" });
  };

  return (
    <footer className="public-footer section-styled" style={sectionStyle}>
      <div className="public-footer-inner">
        <div className="public-footer-about">
          <strong>{footer.name}</strong>
          <p>{footer.tagline}</p>
        </div>
        <div className="public-footer-column">
          <h2>{footer.contactTitle}</h2>
          <ul>
            {(footer.lines || []).map((line) => <li key={line}>{line}</li>)}
          </ul>
        </div>
        <FooterColumn title={footer.exploreTitle} links={footer.exploreLinks} />
        <FooterColumn title={footer.learnTitle} links={footer.learnLinks} />
        <FooterColumn title={footer.infoTitle} links={footer.infoLinks} />
        <FooterColumn title={footer.supportTitle} links={footer.supportLinks} />
      </div>
      <div className="public-footer-bottom">
        <div className="public-footer-notes">
          {creditText && (
            <span className="public-footer-credit">
              {credit.prefix}
              {credit.linkLabel ? (
                <FooterLink
                  item={{ label: credit.linkLabel, href: credit.linkHref }}
                  className="public-footer-credit-link"
                />
              ) : null}
              {credit.suffix}
            </span>
          )}
          <p className="public-footer-design-credit">
            Interface patterns and photography adapted from{" "}
            <a
              href="https://htmlcodex.com/online-education-website-template"
              target="_blank"
              rel="noopener noreferrer"
              aria-describedby={designCreditHintId}
            >
              Edukate by HTML Codex
            </a>{" "}
            under CC BY 4.0.
          </p>
          <span id={designCreditHintId} className="sr-only">Opens in a new tab</span>
          {footer.closingLine && <p className="public-footer-closing">{footer.closingLine}</p>}
          {footer.disclaimer && <p className="public-footer-disclaimer">{footer.disclaimer}</p>}
        </div>
        <button type="button" className="public-back-to-top" onClick={backToTop}>
          <RollingLabel>{ui.backToTop || "Back to top"}</RollingLabel>
        </button>
      </div>
    </footer>
  );
}
