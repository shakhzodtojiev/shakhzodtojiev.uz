"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

const Context = createContext<(text: string) => void>(() => {});

/** Says what was done: "Your reply is up." The message stays visible after the form closes. */
export const useSay = () => useContext(Context);

export function Said({ children }: { children: ReactNode }) {
  const [text, setText] = useState("");

  useEffect(() => {
    if (!text) return;
    const timer = setTimeout(() => setText(""), 6000);
    return () => clearTimeout(timer);
  }, [text]);

  return (
    <Context value={setText}>
      {children}
      <p className="said" role="status">
        {text}
      </p>
    </Context>
  );
}
