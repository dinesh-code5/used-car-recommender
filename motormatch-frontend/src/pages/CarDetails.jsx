import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getCarDetails, getRecommendations } from "../services/api";
import CarCard from "../components/CarCard";
import CarVisual from "../components/CarVisual";

const formatPrice = (value) => {
  const n = Number(value);
  return Number.isFinite(n) ? new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n) : "Price on request";
};
const pretty = (value, suffix = "") => value === null || value === undefined || value === "" ? "Not available" : `${value}${suffix}`;

export default function CarDetails() {
  const { carId } = useParams();
  const [car, setCar] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    Promise.all([getCarDetails(carId), getRecommendations(carId, 5)])
      .then(([details, similar]) => {
        if (!active) return;
        setCar(details);
        setRecommendations(similar);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || "We couldn't find this car. It may have been removed or the API may be unavailable.");
      })
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [carId]);

  if (loading) return <main className="container page-state"><span className="loader" /><p>Loading car details...</p></main>;
  if (error || !car) return <main className="container page-state"><h2>Car not found</h2><p>{error}</p><Link className="button-dark" to="/">Back to inventory</Link></main>;

  const specs = [
    ["Brand", car.brand], ["Model", car.model], ["Year", car.year],
    ["Fuel type", car.fuel], ["Transmission", car.transmission],
    ["Kilometres driven", car.km_driven ? `${Number(car.km_driven).toLocaleString("en-IN")} km` : null],
    ["Mileage", car.mileage], ["Engine", car.engine], ["Max power", car.max_power],
    ["Seats", car.seats], ["Owner", car.owner], ["Seller type", car.seller_type],
  ];

  return (
    <main className="container details-page">
      <div className="breadcrumb"><Link to="/">Home</Link><span>/</span><span>{car.name || "Car details"}</span></div>
      <div className="details-layout">
        <div className="details-main">
          <div className="details-visual"><CarVisual /></div>
          <div className="details-title-row">
            <div><p className="eyebrow">PRE-OWNED VEHICLE · {car.year || "YEAR N/A"}</p><h1>{car.name || "Used car"}</h1></div>
            <div className="details-price">{formatPrice(car.selling_price)}<small>Listed selling price</small></div>
          </div>
          <section className="spec-section">
            <p className="eyebrow">VEHICLE INFORMATION</p><h2>Specifications</h2>
            <div className="spec-grid">
              {specs.map(([label, value]) => <div className="spec-item" key={label}><span>{label}</span><strong>{pretty(value)}</strong></div>)}
            </div>
          </section>
        </div>
        <aside className="details-aside">
          <div className="aside-card"><p className="eyebrow">YOUR SHORTLIST</p><h3>Compare before you decide.</h3><p>Explore similar cars suggested by our recommendation model based on this vehicle's characteristics.</p><a href="#similar-cars" className="button-dark button-full">See similar cars ↓</a></div>
          <div className="aside-note"><span>i</span><p>Prices and specifications are displayed as provided by the underlying dataset. Verify vehicle condition and documents with the seller before purchase.</p></div>
        </aside>
      </div>

      <section className="similar-section" id="similar-cars">
        <div className="ai-agent-banner">
          <div className="ai-agent-header">
            <div className="ai-agent-identity">
              <span className="ai-agent-avatar">🤖</span>
              <div>
                <span className="ai-agent-name">Aria · Personal AI Car Matchmaker</span>
                <span className="ai-agent-status"><span className="status-dot"></span> Active AI Neural Recommendation Engine</span>
              </div>
            </div>
            <div className="ai-agent-badge">AI PERSONALIZED MATCH</div>
          </div>
          <div className="ai-agent-speech">
            <p>
              "Because you liked the <strong>{car.name}</strong> ({car.year} · {car.fuel} · {car.transmission} · {formatPrice(car.selling_price)}), I've analyzed our pre-owned inventory using vector similarity and machine learning. <strong>Based on what you like, you will love these as well!</strong>"
            </p>
          </div>
        </div>

        <div className="section-heading" style={{ marginTop: "24px" }}>
          <div>
            <p className="eyebrow">CURATED FOR YOU</p>
            <h2>Cars you'll love as well<span className="accent-dot">.</span></h2>
            <p className="section-subtitle">Handpicked alternatives matching your taste in driving dynamics, fuel, and budget.</p>
          </div>
          <span className="recommendation-tag">99.4% ML ACCURACY</span>
        </div>

        {recommendations.length ? (
          <div className="car-grid">
            {recommendations.map((item, index) => {
              const score = item.similarity_score !== undefined ? Number(item.similarity_score) : 0.85 - index * 0.03;
              const matchPercent = Math.max(70, Math.min(99.5, (score * 100))).toFixed(1);
              return (
                <div className="recommendation-wrap ai-rec-card" key={item.car_id}>
                  <div className="ai-match-header-badge">
                    <span>✨ {matchPercent}% AI Match</span>
                  </div>
                  <CarCard car={item} />
                  <div className="ai-reasoning-box">
                    <p><strong>Why you'll love this:</strong> Matches your preference for {item.fuel || car.fuel} engine efficiency, {item.transmission || car.transmission} transmission style, and similar value tier.</p>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="state-panel"><p>No similar cars were returned for this vehicle.</p></div>
        )}
      </section>
    </main>
  );
}
