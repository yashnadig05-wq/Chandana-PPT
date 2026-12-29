/** Mounts the same page without Next, using relative paths, so it can be hosted as a private Claude page. */
import { createRoot } from "react-dom/client";
import "@fontsource/marcellus";
import "@fontsource-variable/hanken-grotesk";
import "@fontsource-variable/newsreader/wght-italic.css";
import "../app/globals.css";
import Page from "../app/page";
createRoot(document.getElementById("root")!).render(<Page />);
