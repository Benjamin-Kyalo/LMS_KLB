/**
 * Static label wrapper.
 *
 * The rolling duplication was removed to follow the blueprint's restrained
 * visual direction. The wrapper remains so call sites keep a stable,
 * always-present accessible name with no motion before, during or after use.
 */
export default function RollingLabel({ children, className = "" }) {
  return <span className={`rolling-label ${className}`.trim()}>{children}</span>;
}
