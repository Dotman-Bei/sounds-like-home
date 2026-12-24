/** Shows the page that belongs to the address. */

import { Route, Routes } from "react-router";
import { PAGES } from "./routes";
import { MissingPage } from "./pages/Missing";
import { Frame } from "./ui/Frame";

export function App() {
  return (
    <Frame pages={PAGES}>
      <Routes>
        {PAGES.map(({ path, Page }) => <Route key={path} path={path} element={<Page />} />)}
        <Route path="*" element={<MissingPage />} />
      </Routes>
    </Frame>
  );
}
