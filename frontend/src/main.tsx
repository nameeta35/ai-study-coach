import { createRoot } from "react-dom/client";
import { Library } from "./features/library/Library";
import "./style.css";

createRoot(document.getElementById("root")!).render(<Library />);
