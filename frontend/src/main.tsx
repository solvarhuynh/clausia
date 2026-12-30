import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/geist/index.css";
import "@fontsource-variable/newsreader/opsz.css";
import App from "./App";
import "./styles/base.css";
import "./styles/start.css";
import "./styles/workspace.css";
import "./styles/review.css";
import "./styles/document.css";
import "./styles/slip.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
