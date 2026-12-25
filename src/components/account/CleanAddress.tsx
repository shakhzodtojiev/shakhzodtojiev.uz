"use client";

import { useEffect } from "react";

/** Removes a one-time message from the address, so a refresh doesn't show "GitHub linked" again. */
export function CleanAddress() {
  useEffect(() => window.history.replaceState(null, "", window.location.pathname), []);
  return null;
}
