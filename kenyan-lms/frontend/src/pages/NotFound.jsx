import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { homeFor } from "../utilities/roles";

export default function NotFound() {
  const { user } = useAuth();
  const workspace = homeFor(user);
  const signedIn = Boolean(user && workspace !== "/");

  return (
    <div className="panel panel-pad" style={{ margin: "3rem auto", maxWidth: 420, textAlign: "center" }}>
      <div className="overline">404</div>
      <h1>Page not found</h1>
      <p className="muted">The page you asked for does not exist.</p>
      <Link to={signedIn ? workspace : "/"}>
        {signedIn ? "Return to your workspace" : "Go to the homepage"}
      </Link>
    </div>
  );
}
