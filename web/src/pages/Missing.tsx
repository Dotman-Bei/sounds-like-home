/** Shown for an address that has no page. */

import { Link } from "react-router";

export function MissingPage() {
  return (
    <div className="page">
      <div className="intro">
        <h1>There is no page at this address.</h1>
        <p className="actions"><Link className="action" to="/about">About this project</Link></p>
      </div>
    </div>
  );
}
