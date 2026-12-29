import type { ReactNode } from "react";

const icon = (path: ReactNode) => () => (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="1.5"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{path}</svg>
);

export const ArrowUp = icon(<path d="M9 14.5v-11M4.5 8 9 3.5 13.5 8" />);
export const ArrowDown = icon(<path d="M9 3.5v11M4.5 10 9 14.5 13.5 10" />);
export const Close = icon(<path d="m4.5 4.5 9 9M13.5 4.5l-9 9" />);
export const Plus = icon(<path d="M9 4v10M4 9h10" />);
export const Minus = icon(<path d="M4 9h10" />);
export const Copy = icon(<><rect x="6.5" y="6.5" width="8" height="8" rx="2" /><path d="M11.5 3.5h-6a2 2 0 0 0-2 2v6" /></>);
export const Check = icon(<path d="m4 9.5 3.5 3.5L14 5.5" />);
export const External = icon(<path d="M7.5 4h-2A1.5 1.5 0 0 0 4 5.5v7A1.5 1.5 0 0 0 5.5 14h7a1.5 1.5 0 0 0 1.5-1.5v-2M10.5 3.5h4v4M14.5 3.5 8.5 9.5" />);
export const ArrowLeft = icon(<path d="M14.5 9h-11M8 4.5 3.5 9 8 13.5" />);
export const ArrowRight = icon(<path d="M3.5 9h11M10 4.5 14.5 9 10 13.5" />);
export const Search = icon(<><circle cx="8" cy="8" r="4.5" /><path d="m11.5 11.5 3.5 3.5" /></>);
export const Bookmark = icon(<path d="M5 3.5h8v11.5l-4-3-4 3v-11.5Z" />);
