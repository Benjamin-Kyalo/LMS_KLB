import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

// ProtectedRoute passes a short explanation through redirect state. Show it
// once on the destination, then clear the state so it cannot linger after a
// refresh.
export default function AccessDeniedNotice() {
  const location = useLocation();
  const navigate = useNavigate();
  const [notice, setNotice] = useState(null);
  const routeState = location.state;

  useEffect(() => {
    const next = routeState?.accessDenied;
    if (!next) return;
    setNotice({
      heading: String(next.heading || "").trim(),
      content: String(next.content || "").trim(),
    });
    navigate(`${location.pathname}${location.search}`, { replace: true, state: null });
  }, [routeState, location.pathname, location.search, navigate]);

  if (!notice?.heading && !notice?.content) return null;
  return (
    <div className="notice warn" role="alert" style={{ marginBottom: "1rem" }}>
      {notice.heading && <strong>{notice.heading}</strong>}
      {notice.content && <> {notice.content}</>}
    </div>
  );
}
