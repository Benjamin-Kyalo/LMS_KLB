import RollingLabel from "./RollingLabel";

/**
 * Submit button with a stable, always-visible label.
 *
 * The blueprint removes press animation, so this component keeps the existing
 * call-site API but no longer toggles a transient class or hides any wording.
 */
export default function AnimatedSubmitButton({
  children,
  className = "",
  disabled = false,
  onClick,
  onAnimationEnd: _onAnimationEnd,
  onPointerDown: _onPointerDown,
  ...props
}) {
  return (
    <button
      {...props}
      type={props.type || "submit"}
      className={["auth-submit", className].filter(Boolean).join(" ")}
      disabled={disabled}
      onClick={(event) => {
        if (disabled) return;
        onClick?.(event);
      }}
    >
      <span className="auth-submit-label">
        <RollingLabel>{children}</RollingLabel>
      </span>
    </button>
  );
}
