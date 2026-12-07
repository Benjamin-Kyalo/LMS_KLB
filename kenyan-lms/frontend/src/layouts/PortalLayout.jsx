import { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useSiteContent } from "../context/SiteContentContext";
import RollingLabel from "../components/RollingLabel";
import AccessDeniedNotice from "../components/AccessDeniedNotice";
import { isGuardian, isLearner, roleLabel as roleName, ROLES } from "../utilities/roles";

const MANAGED_NAV_KEYWORDS = {
  learner: {
    home: ["dashboard"],
    courses: ["learning area"],
    textbooks: ["digital library"],
    assignments: ["assignment"],
    quizzes: ["assessment"],
    reports: ["results"],
    notifications: ["notification"],
    profile: ["profile"],
  },
  parent: {
    home: ["dashboard"],
    reports: ["progress"],
    notifications: ["announcement"],
    communications: ["message"],
    profile: ["account"],
  },
};

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

function fromList(values, pattern, fallback) {
  const match = (Array.isArray(values) ? values : []).find(
    (value) => typeof value === "string" && pattern.test(value.trim()),
  );
  return match || fallback;
}

function menuLabel(menu, keywords, fallback) {
  const match = (Array.isArray(menu) ? menu : []).find(
    (label) => typeof label === "string"
      && keywords.some((word) => label.toLowerCase().includes(word)),
  );
  return match || fallback;
}

function PortalNav({ to, children, onNavigate }) {
  return (
    <NavLink
      to={to}
      end={to === "/portal"}
      onClick={onNavigate}
      className={({ isActive }) => `portal-nav-link${isActive ? " active" : ""}`}
    >
      {children}
    </NavLink>
  );
}

export default function PortalLayout() {
  const { user, signOut } = useAuth();
  const { content } = useSiteContent();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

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

  const appPages = content.appPages || {};
  const guardian = isGuardian(user);
  const learner = isLearner(user);
  const roleMenu = guardian ? appPages.menus?.parent : appPages.menus?.learner;
  const portalLabel = guardian ? "Parent portal" : "Learner portal";
  const displayRole = roleName(user) || (guardian ? ROLES.GUARDIAN : learner ? ROLES.LEARNER : "");
  const globalActions = appPages.shared?.globalActions;
  const signOutLabel = fromList(globalActions, /sign[ -]?out|log[ -]?out/i, "Sign out");
  const hideMenuLabel = fromList(globalActions, /^(close|hide menu)$/i, "Hide menu");
  const showMenuLabel = fromList(globalActions, /^menu$/i, "Menu");

  const navLabel = (key, fallback) => {
    const configured = (content.app.portalNav || []).find((item) => item.key === key)?.label || fallback;
    const keywords = MANAGED_NAV_KEYWORDS[guardian ? "parent" : "learner"][key] || [];
    return keywords.length ? menuLabel(roleMenu, keywords, configured) : configured;
  };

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
            <div className="overline" style={{ marginBottom: 0 }}>{content.app.portalBrand}</div>
            <strong>{user?.institution_name || "Your school"}</strong>
          </div>
        </div>

        <div className="portal-account">
          <div style={{ textAlign: "right" }}>
            <div>{user?.full_name || user?.username}</div>
            <div className="muted" style={{ fontSize: "0.75rem" }}>{displayRole}</div>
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
        <PortalNav to="/portal" onNavigate={closeMenu}>{navLabel("home", "Home")}</PortalNav>
        <PortalNav to="/portal/courses" onNavigate={closeMenu}>{navLabel("courses", "My courses")}</PortalNav>
        <PortalNav to="/portal/calendar" onNavigate={closeMenu}>Academic calendar</PortalNav>
        {learner && <PortalNav to="/portal/study-plan" onNavigate={closeMenu}>Study planner</PortalNav>}
        <PortalNav to="/portal/textbooks" onNavigate={closeMenu}>{navLabel("textbooks", "Textbook library")}</PortalNav>
        <PortalNav to="/portal/resources" onNavigate={closeMenu}>{navLabel("resources", "Resources")}</PortalNav>
        <PortalNav to="/portal/saved-resources" onNavigate={closeMenu}>Saved resources</PortalNav>
        <PortalNav to="/portal/documents" onNavigate={closeMenu}>{navLabel("documents", "Documents")}</PortalNav>
        {learner && <PortalNav to="/portal/assignments" onNavigate={closeMenu}>{navLabel("assignments", "Assignments")}</PortalNav>}
        <PortalNav to="/portal/submissions" onNavigate={closeMenu}>{navLabel("submissions", "My submissions")}</PortalNav>
        {learner && <PortalNav to="/portal/quizzes" onNavigate={closeMenu}>{navLabel("quizzes", "Quizzes")}</PortalNav>}
        <PortalNav to="/portal/reports" onNavigate={closeMenu}>{navLabel("reports", "Progress report")}</PortalNav>
        {learner && <PortalNav to="/portal/remediation" onNavigate={closeMenu}>{navLabel("remediation", "My support tasks")}</PortalNav>}
        {learner && <PortalNav to="/portal/mastery" onNavigate={closeMenu}>{navLabel("mastery", "My mastery badges")}</PortalNav>}
        <PortalNav to="/portal/fees" onNavigate={closeMenu}>{navLabel("fees", "Fees")}</PortalNav>
        <PortalNav to="/portal/tutor" onNavigate={closeMenu}>{navLabel("tutor", "Ask the tutor")}</PortalNav>
        <PortalNav to="/portal/communications" onNavigate={closeMenu}>{navLabel("communications", "Messages")}</PortalNav>
        <PortalNav to="/portal/notifications" onNavigate={closeMenu}>{navLabel("notifications", "Notifications")}</PortalNav>
        <PortalNav to="/portal/offline" onNavigate={closeMenu}>{navLabel("offline", "Low-bandwidth status")}</PortalNav>
        <PortalNav to="/portal/profile" onNavigate={closeMenu}>{navLabel("profile", "My profile")}</PortalNav>
        {user?.onboarding?.is_complete === false && (
          <PortalNav to="/onboarding" onNavigate={closeMenu}>Complete setup</PortalNav>
        )}
      </nav>

      <main className="portal-main">
        <AccessDeniedNotice />
        <Outlet />
      </main>
    </div>
  );
}
