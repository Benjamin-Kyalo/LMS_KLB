import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useSiteContent } from "../context/SiteContentContext";
import { canUseAdmin, hasCapability, hasRole, homeFor, isCustomRole } from "../utilities/roles";
import Loading from "./Loading";

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

// A route may be restricted by role, by capability, or by either one. The
// capability path lets a CUSTOM user reach pages enabled for their role while
// built-in users keep the existing role-based behaviour.
export default function ProtectedRoute({ children, roles, capability }) {
  const { user, refreshing } = useAuth();
  const { content } = useSiteContent();
  const location = useLocation();

  // Identity comes only from the server session. Wait for /auth/me/ so a stale
  // cached role can never unlock a protected route.
  if (refreshing) return <Loading />;
  if (!user) return <Navigate to="/login" replace />;

  const roleAllowed = Boolean(roles && hasRole(user, roles));
  const capabilityAllowed = Boolean(capability && hasCapability(user, capability));
  // A capability alone never unlocks the admin portal for a custom role whose
  // own permissions did not include admin.access.
  const customWithoutAdminAccess = isCustomRole(user) && !canUseAdmin(user);
  if ((roles || capability) && (customWithoutAdminAccess || (!roleAllowed && !capabilityAllowed))) {
    // An admin denied a page inside /admin would otherwise bounce to /admin
    // again, so fall back to the public home in that case.
    const home = homeFor(user);
    const denied = content.appPages?.auth?.accessDenied || {};
    const deniedCopy = {
      heading: dotted(denied, "heading", "This area is not available to your account."),
      content: dotted(
        denied,
        "content",
        "Your current account permissions do not allow access to this page. Contact your school administrator if you believe you should have access.",
      ),
      submitLabel: dotted(denied, "submitLabel", "Return to Dashboard"),
    };
    // The wording travels with the redirect; children are never rendered.
    return (
      <>
        <span className="sr-only" role="status">{`${deniedCopy.heading} ${deniedCopy.content}`}</span>
        <Navigate
          to={home && home !== location.pathname ? home : "/"}
          replace
          state={{ accessDenied: deniedCopy }}
        />
      </>
    );
  }
  return children;
}
