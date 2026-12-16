import { Link } from "react-router-dom";

export default function NotFound() {
  return <main className="container page-state"><p className="eyebrow">404 · PAGE NOT FOUND</p><h1>This road ends here.</h1><p>The page you're looking for doesn't exist.</p><Link className="button-dark" to="/">Return to homepage</Link></main>;
}
