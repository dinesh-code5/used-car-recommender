import { useState } from "react";
import { getCarImageUrl } from "../utils/carImages";

export default function CarVisual({ car, compact = false }) {
  const [imgError, setImgError] = useState(false);
  const imageUrl = getCarImageUrl(car);

  if (imageUrl && !imgError) {
    return (
      <div className={`car-visual-photo ${compact ? "compact-photo" : ""}`} aria-label={car?.name || "Car photograph"}>
        <img 
          src={imageUrl} 
          alt={car?.name || "Professional car view"} 
          onError={() => setImgError(true)}
          loading="lazy"
        />
        <div className="car-photo-overlay" />
        <span className="visual-label">{car?.brand ? car.brand.toUpperCase() : "MOTORMATCH SELECT"}</span>
        {!compact && <span className="visual-caption">Verified pre-owned luxury & performance.</span>}
      </div>
    );
  }

  return (
    <div className={`car-visual ${compact ? "car-visual-compact" : ""}`} aria-label="Car illustration">
      <span className="visual-label">MOTORMATCH SELECT</span>
      <svg viewBox="0 0 520 230" role="img" aria-hidden="true">
        <ellipse cx="260" cy="190" rx="190" ry="13" fill="#172b3b" opacity=".12" />
        <path d="M78 151 98 112c8-16 23-25 42-29l69-13c18-4 34-1 48 10l42 32 79 10c18 2 31 13 36 29l7 25H70l8-25c2-7 2-9 0 0Z" fill="#24475a"/>
        <path d="m155 105 58-12c14-3 25-1 36 8l32 26H135l20-22Z" fill="#c8d9dc"/>
        <path d="m259 101 30 25h96l-3-7-70-9-39-29c-5-4-9-6-14-7v27Z" fill="#d9e6e5"/>
        <path d="M78 153h390v19H75l3-19Z" fill="#193344"/>
        <path d="M94 147h28m300 0h20" stroke="#f1c36a" strokeWidth="7" strokeLinecap="round"/>
        <circle cx="157" cy="177" r="31" fill="#182b37"/>
        <circle cx="157" cy="177" r="17" fill="#b9c5c7"/>
        <circle cx="157" cy="177" r="7" fill="#6f858c"/>
        <circle cx="384" cy="177" r="31" fill="#182b37"/>
        <circle cx="384" cy="177" r="17" fill="#b9c5c7"/>
        <circle cx="384" cy="177" r="7" fill="#6f858c"/>
      </svg>
      <span className="visual-caption">Your next drive starts here.</span>
    </div>
  );
}
