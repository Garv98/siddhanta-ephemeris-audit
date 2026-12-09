import { useEffect, useState } from "react";
import { DriftPage } from "./pages/DriftPage";
import { EclipsesPage } from "./pages/EclipsesPage";
import { MethodPage } from "./pages/MethodPage";
import { PanchangaPage } from "./pages/PanchangaPage";

const PAGES = [
  { id: "panchanga", label: "Pañcāṅga", el: <PanchangaPage /> },
  { id: "drift", label: "Drift", el: <DriftPage /> },
  { id: "eclipses", label: "Eclipses", el: <EclipsesPage /> },
  { id: "method", label: "Method", el: <MethodPage /> },
];

const current = () => PAGES.find((p) => `#${p.id}` === window.location.hash)?.id ?? "panchanga";

export default function App() {
  const [page, setPage] = useState(current());
  useEffect(() => {
    const on = () => { setPage(current()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  return (
    <>
      <header className="masthead">
        <div className="masthead-inner">
          <div>
            <p className="gloss" lang="sa">सूर्यसिद्धान्त · आर्यभटीय</p>
            <h1>Sūrya Siddhānta <em>&amp;</em> Āryabhaṭīya <em>against</em> JPL DE441</h1>
            <p className="sub">Computational assessment of classical Indian astronomical models: accuracy and long-term drift, 5–2500 CE</p>
          </div>
          <nav className="tabs" aria-label="Sections">
            {PAGES.map((p) => (
              <a key={p.id} href={`#${p.id}`} aria-current={page === p.id ? "page" : undefined}>{p.label}</a>
            ))}
          </nav>
        </div>
      </header>
      <main>{PAGES.find((p) => p.id === page)!.el}</main>
      <footer>
        Classical engine verified against Burgess (1860) and Clark (1930). Reference: JPL DE441 via Skyfield.
        Eclipses: NASA Five Millennium Catalog.
      </footer>
    </>
  );
}
