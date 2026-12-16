import { useEffect, useMemo, useState } from "react";
import { getCars } from "../services/api";
import CarCard from "../components/CarCard";
import SearchBar from "../components/SearchBar";
import CarVisual from "../components/CarVisual";

const PAGE_SIZE = 12;

export default function Home() {
  const [cars, setCars] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [fuel, setFuel] = useState("all");
  const [transmission, setTransmission] = useState("all");
  const [sort, setSort] = useState("recommended");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    getCars({ skip: page * PAGE_SIZE, limit: PAGE_SIZE })
      .then((result) => {
        if (!active) return;
        setCars(result.cars || []);
        setTotal(Number(result.total) || 0);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.response?.data?.detail || "Could not load the car inventory. Check that the FastAPI server is running.");
      })
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [page]);

  const filteredCars = useMemo(() => {
    let result = cars.filter((car) => {
      const haystack = `${car.name || ""} ${car.brand || ""} ${car.model || ""}`.toLowerCase();
      const matchesSearch = !search || haystack.includes(search.toLowerCase());
      const matchesFuel = fuel === "all" || String(car.fuel || "").toLowerCase() === fuel;
      const matchesTransmission = transmission === "all" || String(car.transmission || "").toLowerCase() === transmission;
      return matchesSearch && matchesFuel && matchesTransmission;
    });
    if (sort === "price-low") result = [...result].sort((a, b) => Number(a.selling_price) - Number(b.selling_price));
    if (sort === "price-high") result = [...result].sort((a, b) => Number(b.selling_price) - Number(a.selling_price));
    if (sort === "year-new") result = [...result].sort((a, b) => Number(b.year) - Number(a.year));
    return result;
  }, [cars, search, fuel, transmission, sort]);

  const submitSearch = (event) => {
    event.preventDefault();
    setSearch(searchInput.trim());
    setPage(0);
    document.getElementById("inventory")?.scrollIntoView({ behavior: "smooth" });
  };

  const resetFilters = () => {
    setSearchInput("");
    setSearch("");
    setFuel("all");
    setTransmission("all");
    setSort("recommended");
  };

  return (
    <>
      <section className="hero">
        <div className="container hero-grid">
          <div className="hero-copy">
            <p className="eyebrow hero-eyebrow"><span className="eyebrow-dot" /> THE SMARTER WAY TO BUY USED</p>
            <h1>Good cars.<br /><span>Better decisions.</span></h1>
            <p className="hero-description">Find a pre-owned car that fits your budget, your needs and your next big plan.</p>
            <SearchBar value={searchInput} onChange={setSearchInput} onSubmit={submitSearch} />
            <div className="hero-trust">
              <span><b>✓</b> Explore real inventory</span>
              <span><b>✓</b> Discover similar cars</span>
            </div>
          </div>
          <div className="hero-art"><CarVisual /></div>
          <div className="hero-index">01 <span>/</span> FIND YOUR DRIVE</div>
        </div>
      </section>

      <section className="inventory-section container" id="inventory">
        <div className="section-heading">
          <div>
            <p className="eyebrow">THE COLLECTION</p>
            <h2>Find your next car<span className="accent-dot">.</span></h2>
            <p className="section-subtitle">Explore the available inventory and find the right match.</p>
          </div>
          <div className="inventory-count"><strong>{total.toLocaleString("en-IN")}</strong><span>cars in inventory</span></div>
        </div>

        <div className="filter-toolbar">
          <div className="filter-group">
            <label htmlFor="fuel-filter">Fuel</label>
            <select id="fuel-filter" value={fuel} onChange={(e) => setFuel(e.target.value)}>
              <option value="all">All fuel types</option>
              <option value="petrol">Petrol</option>
              <option value="diesel">Diesel</option>
              <option value="cng">CNG</option>
              <option value="lpg">LPG</option>
              <option value="electric">Electric</option>
            </select>
          </div>
          <div className="filter-group">
            <label htmlFor="transmission-filter">Transmission</label>
            <select id="transmission-filter" value={transmission} onChange={(e) => setTransmission(e.target.value)}>
              <option value="all">All transmissions</option>
              <option value="manual">Manual</option>
              <option value="automatic">Automatic</option>
            </select>
          </div>
          <div className="filter-group sort-group">
            <label htmlFor="sort-filter">Sort by</label>
            <select id="sort-filter" value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="recommended">Default order</option>
              <option value="price-low">Price: low to high</option>
              <option value="price-high">Price: high to low</option>
              <option value="year-new">Newest year</option>
            </select>
          </div>
          <button className="reset-button" onClick={resetFilters}>Reset filters ↺</button>
        </div>

        {loading ? (
          <div className="state-panel"><span className="loader" /><p>Finding cars for you...</p></div>
        ) : error ? (
          <div className="state-panel error-panel"><strong>Inventory unavailable</strong><p>{error}</p><button className="button-dark" onClick={() => setPage((p) => p)}>Try again</button></div>
        ) : filteredCars.length ? (
          <>
            <div className="results-line"><span>Showing <strong>{filteredCars.length}</strong> cars on this page</span>{search && <button onClick={resetFilters}>Clear search ×</button>}</div>
            <div className="car-grid">
              {filteredCars.map((car) => <CarCard key={car.car_id} car={car} />)}
            </div>
            <div className="pagination">
              <button disabled={page === 0} onClick={() => { setPage((p) => p - 1); document.getElementById("inventory")?.scrollIntoView({ behavior: "smooth" }); }}>← Previous</button>
              <span>Page <strong>{page + 1}</strong> of {Math.max(1, Math.ceil(total / PAGE_SIZE))}</span>
              <button disabled={(page + 1) * PAGE_SIZE >= total} onClick={() => { setPage((p) => p + 1); document.getElementById("inventory")?.scrollIntoView({ behavior: "smooth" }); }}>Next →</button>
            </div>
          </>
        ) : (
          <div className="state-panel"><strong>No matching cars on this page</strong><p>Try changing your filters or search terms.</p><button className="button-dark" onClick={resetFilters}>Clear filters</button></div>
        )}
      </section>

      <section className="how-section" id="how-it-works">
        <div className="container how-inner">
          <div><p className="eyebrow">A BETTER WAY TO CHOOSE</p><h2>More than a listing.<br /><span>A smarter shortlist.</span></h2></div>
          <div className="how-copy"><span className="how-number">01</span><div><h3>Start with a car you like</h3><p>Explore the available cars and open any listing to see its specifications.</p></div></div>
          <div className="how-copy"><span className="how-number">02</span><div><h3>Discover similar options</h3><p>Our recommendation model finds vehicles with similar characteristics to help you compare alternatives.</p></div></div>
        </div>
      </section>
    </>
  );
}
