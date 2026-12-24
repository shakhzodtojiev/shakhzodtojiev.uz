"use client";

import { useEffect } from "react";

/** Bir martalik xabar manzilda qolmaydi: keyingi yangilanishda "GitHub ulandi" yana chiqmaydi. */
export function CleanAddress() {
  useEffect(() => window.history.replaceState(null, "", window.location.pathname), []);
  return null;
}
