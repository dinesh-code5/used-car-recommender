import { Link } from "react-router-dom";
import CarVisual from "./CarVisual";

const money = (value) => {
  const n = Number(value);
  return Number.isFinite(n)
    ? new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n)
    : "Price on request";
};

const display = (value, suffix = "") => {
  if (value === null || value === undefined || value === "") return "—";
  return `${value}${suffix}`;
};

export default function CarCard({ car }) {
  const id = car.car_id ?? car.id;
  return (
    <article className="car-card">
      <Link to={`/cars/${id}`} className="car-card-image" aria-label={`View ${car.name || "car"}`}>
        <CarVisual car={car} compact />
        <span className="image-chip">{car.year || "Used"}</span>
      </Link>
      <div className="car-card-body">
        <div className="car-card-heading">
          <div>
            <p className="eyebrow">{car.brand || "PRE-OWNED"} {car.model || ""}</p>
            <h3><Link to={`/cars/${id}`}>{car.name || "Used car"}</Link></h3>
          </div>
          <span className="card-arrow">↗</span>
        </div>
        <p className="car-price">{money(car.selling_price)}</p>
        <div className="car-specs">
          <span>{display(car.km_driven, " km")}</span>
          <span>{display(car.fuel)}</span>
          <span>{display(car.transmission)}</span>
        </div>
        <Link to={`/cars/${id}`} className="card-link">View details <span>→</span></Link>
      </div>
    </article>
  );
}
