import { useEffect, useState } from "react";
import { api } from "../services/api";

export function useDashboardPreferences() {
  const [layout, setLayout] = useState({ hidden: [], order: [] });
  const [loaded, setLoaded] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api.get("/auth/dashboard-preferences/")
      .then((result) => {
        if (active) setLayout({ hidden: result.layout?.hidden || [], order: result.layout?.order || [] });
      })
      .catch((requestError) => { if (active) setError(requestError.message); })
      .finally(() => { if (active) setLoaded(true); });
    return () => { active = false; };
  }, []);

  async function save() {
    setSaving(true);
    setError("");
    try {
      const result = await api.patch("/auth/dashboard-preferences/", { layout });
      setLayout({ hidden: result.layout?.hidden || [], order: result.layout?.order || [] });
      return true;
    } catch (requestError) {
      setError(requestError.message);
      return false;
    } finally {
      setSaving(false);
    }
  }

  return { layout, setLayout, loaded, saving, error, save };
}

export function orderedSections(sectionIds, order = []) {
  const rank = new Map(order.map((id, index) => [id, index]));
  return [...sectionIds].sort((a, b) => (rank.get(a) ?? sectionIds.indexOf(a)) - (rank.get(b) ?? sectionIds.indexOf(b)));
}
