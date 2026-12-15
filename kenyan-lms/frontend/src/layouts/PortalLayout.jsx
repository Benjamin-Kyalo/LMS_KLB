import { useEffect, useMemo, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useSiteContent } from "../context/SiteContentContext";
import { useList } from "../hooks/useApi";
import RollingLabel from "../components/RollingLabel";
import AccessDeniedNotice from "../components/AccessDeniedNotice";
import GlobalSearch from "../components/GlobalSearch";
import { isGuardian, isLearner, roleLabel as roleName, ROLES } from "../utilities/roles";

const MANAGED_NAV_KEYWORDS = {
  learner: {
    home: ["dashboard"],
    courses: ["learning area", "course"],
    textbooks: ["digital library", "textbook"],
    assignments: ["assignment"],
    quizzes: ["assessment", "quiz"],
    submissions: ["submission"],
    reports: ["results", "progress"],
    notifications: ["notification"],
    profile: ["profile"],
    communications: ["message"],
  },
  parent: {
    home: ["dashboard"],
    reports: ["progress", "results"],
    notifications: ["announcement", "notification"],
    communications: ["message"],
    profile: ["account", "profile"],
  },
};

function fromList(values, pattern, fallback) {
  const match = (Array.isArray(values) ? values : []).find(
    (value) => typeof value === "string" && pattern.test(value.trim()),
  );
  return match || fallback;
}

function menuLabel(menu, keywords, fallback) {
  const match = (Array.isArray(menu) ? menu : []).find(
    (label) => typeof label === "string" && keywords.some((word) => label.toLowerCase().includes(word)),
  );
  return match || fallback;
}

function PortalNav({ to, children, onNavigate, end = false }) {
  return (
    <NavLink
      to={to}
      end={end}
      onClick={onNavigate}
      className={({ isActive }) => `portal-nav-link${isActive ? " active" : ""}`}
    >
      {children}
    </NavLink>
  );
}

const safeStorage = {
  get(key) {
    try { return typeof localStorage !== "undefined" ? localStorage.getItem(key) : ""; } catch { return ""; }
  },
  set(key, value) {
    try { if (typeof localStorage !== "undefined") localStorage.setItem(key, value); } catch { /* ignore */ }
  },
};

export default function PortalLayout() {
  const { user, signOut } = useAuth();
  const { content } = useSiteContent();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const guardian = isGuardian(user);
  const learner = isLearner(user);
  const learnersQuery = useList(guardian ? "/reports/my-learners/" : null);
  const linkedLearners = learnersQuery.data?.results || learnersQuery.data || [];
  const [selectedLearnerId, setSelectedLearnerId] = useState(() => safeStorage.get("klb.portal.learner") || "");

  useEffect(() => {
    if (!guardian || !linkedLearners.length) return;
    const exists = linkedLearners.some((l) => String(l.id) === String(selectedLearnerId));
    if (!selectedLearnerId || !exists) {
      const next = String(linkedLearners[0].id);
      setSelectedLearnerId(next);
      safeStorage.set("klb.portal.learner", next);
    }
  }, [guardian, linkedLearners, selectedLearnerId]);

  function handleLearnerChange(value) {
    setSelectedLearnerId(value);
    safeStorage.set("klb.portal.learner", value);
    if (typeof window !== "undefined") window.dispatchEvent(new CustomEvent("klb:portal-learner-change", { detail: value }));
  }

  async function handleLogout() {
    await signOut();
    navigate("/login");
  }

  const closeMenu = () => setMenuOpen(false);

  useEffect(() => {
    if (!menuOpen) return undefined;
    const closeOnEscape = (event) => {
      if (event.key === "Escape") closeMenu();
    };
    document.addEventListener("keydown", closeOnEscape);
    return () => document.removeEventListener("keydown", closeOnEscape);
  }, [menuOpen]);

  const appPages = content?.appPages || {};
  const roleMenu = guardian ? appPages.menus?.parent : appPages.menus?.learner;
  const portalLabel = guardian ? "Parent portal" : "Learner portal";
  const displayRole = roleName(user) || (guardian ? ROLES.GUARDIAN : learner ? ROLES.LEARNER : "");
  const globalActions = appPages.shared?.globalActions;
  const signOutLabel = fromList(globalActions, /sign[ -]?out|log[ -]?out/i, "Sign out");
  const hideMenuLabel = fromList(globalActions, /^(close|hide menu)$/i, "Hide menu");
  const showMenuLabel = fromList(globalActions, /^menu$/i, "Menu");
  const navLabel = (key, fallback) => {
    const configured = (content?.app?.portalNav || []).find((item) => item.key === key)?.label || fallback;
    const keywords = MANAGED_NAV_KEYWORDS[guardian ? "parent" : "learner"][key] || [];
    return keywords.length ? menuLabel(roleMenu, keywords, configured) : configured;
  };

  const groups = guardian ? [
    { heading: "Overview", items: [
      { to: "/portal", label: navLabel("home", "My Dashboard"), end: true },
      { to: "/portal/reports", label: navLabel("reports", "Learning Progress") },
      { to: "/portal/calendar", label: "Academic calendar" },
    ]},
    { heading: "Learning", items: [
      { to: "/portal/courses", label: navLabel("courses", "Courses") },
      { to: "/portal/textbooks", label: navLabel("textbooks", "Textbook library") },
      { to: "/portal/resources", label: "Resources" },
      { to: "/portal/saved-resources", label: "Saved resources" },
      { to: "/portal/submissions", label: "Submissions & feedback" },
    ]},
    { heading: "School", items: [
      { to: "/portal/communications", label: navLabel("communications", "Messages") },
      { to: "/portal/notifications", label: navLabel("notifications", "School Announcements") },
      { to: "/portal/fees", label: navLabel("fees", "Fees") },
      { to: "/portal/documents", label: navLabel("documents", "Documents") },
    ]},
    { heading: "Account", items: [
      { to: "/portal/offline", label: navLabel("offline", "Low-bandwidth status") },
      { to: "/portal/profile", label: navLabel("profile", "My Account") },
    ]},
  ] : [
    { heading: "Learning", items: [
      { to: "/portal", label: navLabel("home", "My Dashboard"), end: true },
      { to: "/portal/courses", label: navLabel("courses", "My courses") },
      { to: "/portal/textbooks", label: navLabel("textbooks", "Textbook library") },
      { to: "/portal/resources", label: "Resources" },
      { to: "/portal/saved-resources", label: "Saved resources" },
    ]},
    { heading: "Work & progress", items: [
      { to: "/portal/assignments", label: navLabel("assignments", "My Assignments") },
      { to: "/portal/submissions", label: navLabel("submissions", "My submissions") },
      { to: "/portal/quizzes", label: navLabel("quizzes", "My Assessments") },
      { to: "/portal/reports", label: navLabel("reports", "My Results") },
      { to: "/portal/mastery", label: navLabel("mastery", "My mastery") },
      { to: "/portal/remediation", label: navLabel("remediation", "Support tasks") },
    ]},
    { heading: "Schedule & messages", items: [
      { to: "/portal/calendar", label: "Academic calendar" },
      { to: "/portal/study-plan", label: "Study planner" },
      { to: "/portal/communications", label: navLabel("communications", "Messages") },
      { to: "/portal/notifications", label: navLabel("notifications", "My Notifications") },
    ]},
    { heading: "Account", items: [
      { to: "/portal/fees", label: navLabel("fees", "Fees") },
      { to: "/portal/documents", label: navLabel("documents", "Documents") },
      { to: "/portal/tutor", label: navLabel("tutor", "Ask the tutor") },
      { to: "/portal/offline", label: navLabel("offline", "Low-bandwidth status") },
      { to: "/portal/profile", label: navLabel("profile", "My Profile") },
    ]},
  ];

  const selectedLearner = useMemo(
    () => linkedLearners.find((l) => String(l.id) === String(selectedLearnerId)) || linkedLearners[0],
    [linkedLearners, selectedLearnerId]
  );

  return (
    <div className="portal-shell">
      <header className="portal-header">
        <div className="portal-brand">
          <img
            src={user?.institution_logo || "/mark.svg"}
            alt=""
            className="school-logo"
            onError={(event) => { event.currentTarget.src = "/mark.svg"; }}
          />
          <div>
            <div className="overline portal-brand-eyebrow">{content?.app?.portalBrand || "KLB Elimu"}</div>
            <strong>{user?.institution_name || "Your school"}</strong>
          </div>
        </div>

        <div className="portal-account">
          <GlobalSearch />
          {guardian && linkedLearners.length > 0 ? (
            <label className="portal-child-switcher">
              <span className="muted small">Viewing</span>
              <select
                value={selectedLearnerId}
                onChange={(e) => handleLearnerChange(e.target.value)}
                aria-label="Select learner"
              >
                {linkedLearners.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.learner_name || l.name || `Learner ${l.id}`}{l.class_name ? ` (${l.class_name})` : ""}
                  </option>
                ))}
              </select>
            </label>
          ) : null}
          <div className="portal-account-copy">
            <div>{user?.full_name || user?.username}</div>
            <div className="muted">{displayRole}{selectedLearner && guardian ? ` · ${selectedLearner.learner_name || ""}` : ""}</div>
          </div>
          <button className="ghost small" onClick={handleLogout} aria-label={signOutLabel}>
            <RollingLabel>{signOutLabel}</RollingLabel>
          </button>
          <button
            className="secondary mobile-nav-toggle"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-expanded={menuOpen}
            aria-controls="portal-nav"
          >
            {menuOpen ? <RollingLabel>{hideMenuLabel}</RollingLabel> : <RollingLabel>{showMenuLabel}</RollingLabel>}
          </button>
        </div>
      </header>

      <nav id="portal-nav" className={`portal-nav${menuOpen ? " is-open" : ""}`} aria-label={portalLabel}>
        {groups.map((group) => (
          <div className="portal-nav-group" key={group.heading}>
            <p className="portal-nav-heading">{group.heading}</p>
            <div className="portal-nav-items">
              {group.items.map((item) => (
                <PortalNav key={item.to} to={item.to} end={item.end} onNavigate={closeMenu}>
                  {item.label}
                </PortalNav>
              ))}
            </div>
          </div>
        ))}
        {user?.onboarding?.is_complete === false && (
          <div className="portal-nav-group">
            <p className="portal-nav-heading">Setup</p>
            <div className="portal-nav-items">
              <PortalNav to="/onboarding" onNavigate={closeMenu}>Complete setup</PortalNav>
            </div>
          </div>
        )}
      </nav>

      <main className="portal-main">
        <AccessDeniedNotice />
        <Outlet context={{ selectedLearnerId, selectedLearner, linkedLearners }} />
      </main>
    </div>
  );
}
