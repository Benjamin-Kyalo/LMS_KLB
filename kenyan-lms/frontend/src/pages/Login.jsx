import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useSiteContent } from "../context/SiteContentContext";
import PublicFooter from "../components/PublicFooter";
import AnimatedSubmitButton from "../components/AnimatedSubmitButton";
import RollingLabel from "../components/RollingLabel";
import { useSectionStyle } from "../styles/sectionStyles";
import { useAppCopy } from "../utilities/appCopy";
import { canUseAdmin, homeFor, ROLES } from "../utilities/roles";

export default function Login({ variant = "standard" }) {
  const { signIn, loading, error } = useAuth();
  const { content } = useSiteContent();
  const copy = useAppCopy();
  const loginCopy = content.auth.login;
  const signInCopy = {
    heading: copy("auth.signIn.heading", "Welcome back"),
    supporting: copy("auth.signIn.supporting", loginCopy.publicIntro),
    usernameLabel: copy("auth.signIn.usernameLabel", "Username"),
    passwordLabel: copy("auth.signIn.passwordLabel", "Password"),
    submitLabel: copy("auth.signIn.submitLabel", "Sign in"),
    forgotLabel: copy("auth.signIn.forgotLabel", "Forgot your password?"),
    newUser: copy("auth.signIn.newUser", loginCopy.publicIntro),
  };
  const hero = content.hero;
  const messages = content.messages || {};
  const invalidLogin = messages.errors?.invalidLogin
    || "We could not verify those sign-in details. Check your username and password and try again.";
  const checkingAccount = messages.loading?.[6] || "Checking your account...";
  const navigate = useNavigate();
  const sectionStyle = useSectionStyle("login");
  const [params] = useSearchParams();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [localError, setLocalError] = useState(null);
  const role = String(params.get("role") || "").toUpperCase();
  const isAdmin = variant === "admin";

  async function handleSubmit(e) {
    e.preventDefault();
    setLocalError(null);
    try {
      const data = await signIn(username, password);
      if (isAdmin && !canUseAdmin(data.user)) {
        setLocalError("This account uses the learner and guardian portal, not the staff portal.");
        return;
      }
      if (data.must_change_password) {
        navigate(isAdmin || canUseAdmin(data.user) ? "/admin/profile" : "/portal/profile");
        return;
      }
      if (data.user?.onboarding?.is_complete === false) {
        navigate("/onboarding");
        return;
      }
      navigate(variant === "portal" ? "/portal" : homeFor(data.user));
    } catch {
      setLocalError(invalidLogin);
    }
  }

  return (
    <>
      <main className="login-page">
        <div className="login-story section-styled" style={sectionStyle}>
          <img
            className="login-story-photo"
            src={loginCopy.storyImageSrc || hero.imageSrc || "/images/signin-time.jpg"}
            alt=""
            aria-hidden="true"
          />
          <div className="login-story-scrim" aria-hidden="true" />
          <div className="display" style={{ fontSize: "1.6rem", fontWeight: 700 }}>
            {content.header.brand.name}
          </div>
          <div>
            <h1 className="auth-story-headline">
              {isAdmin ? loginCopy.adminHeading : loginCopy.publicHeading}
            </h1>
            <p className="auth-story-copy">
              {loginCopy.storyCopy}
            </p>
          </div>
          {loginCopy.footnote && (
            <div className="muted" style={{ color: "var(--ramp-300)", fontSize: "0.8rem" }}>
              {loginCopy.footnote}
            </div>
          )}
        </div>

        <div className="login-panel">
          <form className="auth-card-enter" onSubmit={handleSubmit} style={{ width: "100%", maxWidth: 380 }}>
            <div className="overline">{isAdmin ? (content.auth.admin?.overline || "Administration portal") : "Sign in"}</div>
            <h2>{isAdmin ? "Administrator sign in" : signInCopy.heading}</h2>
            <p className="muted">
              {isAdmin ? loginCopy.adminIntro : signInCopy.supporting}
            </p>
            {role && ROLES[role] && (
              <div className="notice info" style={{ margin: "0.75rem 0" }}>Signing in as {ROLES[role]}</div>
            )}
            {params.get("registered") === "teacher" && (
              <div className="notice warn" style={{ margin: "0.75rem 0" }}>
                Your teacher account was created. It becomes active after approval by a school administrator.
              </div>
            )}
            {loading && (
              <div className="notice info" role="status" style={{ margin: "0.75rem 0" }}>
                {checkingAccount}
              </div>
            )}
            {(error || localError) && (
              <div className="notice error" role="alert" style={{ margin: "0.75rem 0" }}>
                {localError || (error && invalidLogin)}
              </div>
            )}
            <div style={{ margin: "0.9rem 0" }}>
              <label htmlFor="username">{signInCopy.usernameLabel}</label>
              <input id="username" value={username} onChange={(e) => setUsername(e.target.value)} required />
            </div>
            <div style={{ margin: "0.9rem 0" }}>
              <label htmlFor="password">{signInCopy.passwordLabel}</label>
              <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            <AnimatedSubmitButton disabled={loading} aria-busy={loading || undefined} style={{ width: "100%" }}>
              {signInCopy.submitLabel}
            </AnimatedSubmitButton>
            <div className="login-links">
              {isAdmin ? (
                <>
                  <Link to="/admin/signup" className="button-link login-link-primary">
                    <RollingLabel>Redeem an administrator invitation</RollingLabel>
                  </Link>
                  <Link to="/" className="button-link login-link-secondary">
                    <RollingLabel>Back to homepage</RollingLabel>
                  </Link>
                </>
              ) : (
                <>
                  <Link to="/reset-password" className="button-link login-link-secondary">
                    <RollingLabel>{signInCopy.forgotLabel}</RollingLabel>
                  </Link>
                  <Link to="/register" className="button-link login-link-primary">
                    <RollingLabel>Create a learner, guardian or teacher account</RollingLabel>
                  </Link>
                </>
              )}
            </div>
            {!isAdmin && (
              <p className="muted" style={{ margin: "0.75rem 0 0" }}>{signInCopy.newUser}</p>
            )}
          </form>
        </div>
      </main>
      <PublicFooter />
    </>
  );
}
