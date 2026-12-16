import { Link, NavLink } from "react-router-dom";

export default function Navbar() {
  return (
    <header className="site-header">
      <div className="container nav-inner">
        <Link to="/" className="brand" aria-label="MotorMatch home">
          <span className="brand-mark">M</span>
          <span>motor<span className="brand-light">match</span></span>
        </Link>
        <nav className="nav-links">
          <NavLink to="/" end>Explore cars</NavLink>
          <a href="/#how-it-works">How it works</a>
        </nav>
        <a className="nav-cta" href="/#inventory">Find your car <span>↗</span></a>
      </div>
    </header>
  );
}
