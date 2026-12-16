import { useOutletContext } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { isGuardian } from "../utilities/roles";

/**
 * Shared access to the guardian's selected learner.
 *
 * The portal shell owns the switcher and publishes the selection through the
 * outlet context. Pages use this hook to label and, where the API allows it,
 * scope what they show. Learner accounts always get an unscoped view of their
 * own records.
 */
export default function usePortalChild() {
  const { user } = useAuth();
  const outlet = useOutletContext() || {};
  const guardian = isGuardian(user);

  const selectedLearnerId = guardian ? outlet.selectedLearnerId : null;
  const learnerParams = selectedLearnerId ? { learner: selectedLearnerId } : {};
  const learnerQuery = selectedLearnerId
    ? `?learner=${encodeURIComponent(selectedLearnerId)}`
    : "";

  return {
    isGuardian: guardian,
    selectedLearnerId,
    selectedLearner: guardian ? outlet.selectedLearner : null,
    linkedLearners: guardian ? outlet.linkedLearners || [] : [],
    learnerParams,
    learnerQuery,
  };
}
