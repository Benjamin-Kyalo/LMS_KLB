import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import { useSiteContent } from "../context/SiteContentContext";
import { useToast } from "../context/ToastContext";
import PublicHeader from "../components/PublicHeader";
import PublicFooter from "../components/PublicFooter";
import AnimatedSubmitButton from "../components/AnimatedSubmitButton";
import { readableError } from "../utilities/errorCopy";

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

export default function PasswordReset() {
  const { uid, token } = useParams();
  const navigate = useNavigate();
  const { push } = useToast();
  const { content } = useSiteContent();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  const confirming = Boolean(uid && token);
  const appPages = content.appPages || {};
  const forgotCopy = appPages.auth?.forgotPassword || {};
  const resetCopy = appPages.auth?.resetPassword || {};
  const passwordMismatch = dotted(
    content,
    "appPages.shared.errors.passwordMismatch",
    "The passwords you entered do not match. Check both fields and try again.",
  );
  const somethingWrong = dotted(
    content,
    "appPages.shared.errors.somethingWrong",
    content.messages?.errors?.somethingWrong
      || "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.",
  );

  useEffect(() => {
    setMessage(dotted(
      confirming ? resetCopy : forgotCopy,
      "content",
      confirming ? "Choose a new password for your account." : "",
    ) || null);
  }, [confirming, forgotCopy.content, resetCopy.content]);

  async function requestReset(e) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const result = await api.post("/auth/password/reset/request/", { email });
      setMessage(result?.detail || dotted(
        forgotCopy,
        "confirmation",
        "Password reset instructions have been sent to the registered email address, if an account matches the details provided.",
      ));
      push("Reset request submitted.", "success");
    } catch (err) {
      setError(readableError(err, somethingWrong));
    } finally {
      setSaving(false);
    }
  }

  async function confirmReset(e) {
    e.preventDefault();
    if (password !== confirm) {
      setError(passwordMismatch);
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await api.post("/auth/password/reset/confirm/", {
        uid,
        token,
        new_password: password,
      });
      push(dotted(
        resetCopy,
        "success",
        "Your password has been updated. You can now sign in using your new credentials.",
      ), "success");
      navigate("/login");
    } catch (err) {
      setError(readableError(err, somethingWrong));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="public-auth-page">
      <PublicHeader links={[]} ariaLabel="Password reset navigation" showSignIn={false} />
      <main className="public-auth-main">
        <div className="public-auth-card">
          <h2>{dotted(
            confirming ? resetCopy : forgotCopy,
            "heading",
            confirming ? "Set a new password" : "Reset your password",
          )}</h2>
          {message && <div className="notice info" role="status">{message}</div>}
          {error && <div className="notice error" role="alert">{error}</div>}
          {confirming ? (
            <form onSubmit={confirmReset}>
              <div style={{ margin: "0.9rem 0" }}>
                <label htmlFor="new-password">{dotted(resetCopy, "passwordLabel", "New password")}</label>
                <input id="new-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
              </div>
              <div style={{ margin: "0.9rem 0" }}>
                <label htmlFor="confirm-password">{dotted(resetCopy, "confirmLabel", "Confirm new password")}</label>
                <input id="confirm-password" type="password" value={confirm} onChange={(e) => setConfirm(e.target.value)} required />
              </div>
              <AnimatedSubmitButton disabled={saving} style={{ width: "100%" }}>
                {saving ? "Resetting…" : dotted(resetCopy, "submitLabel", "Update Password")}
              </AnimatedSubmitButton>
            </form>
          ) : (
            <form onSubmit={requestReset}>
              <div style={{ margin: "0.9rem 0" }}>
                <label htmlFor="email">Email address</label>
                <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              </div>
              <AnimatedSubmitButton disabled={saving} style={{ width: "100%" }}>
                {saving ? "Sending…" : dotted(forgotCopy, "submitLabel", "Send Reset Instructions")}
              </AnimatedSubmitButton>
            </form>
          )}
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
