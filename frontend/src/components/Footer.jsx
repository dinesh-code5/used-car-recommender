import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="container footer-inner">
        <Link to="/" className="brand footer-brand">
          <span className="brand-mark">M</span>
          <span>motor<span className="brand-light">match</span></span>
        </Link>
        <p>Find a car that fits your life.</p>
        <span className="footer-copy">© {new Date().getFullYear()} MotorMatch</span>
      </div>
    </footer>
  );
}
