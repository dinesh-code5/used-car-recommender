export default function SearchBar({ value, onChange, onSubmit }) {
  return (
    <form className="search-bar" onSubmit={onSubmit}>
      <span className="search-icon" aria-hidden="true">⌕</span>
      <input
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Search by car name, brand or model"
        aria-label="Search cars"
      />
      <button type="submit">Search cars <span>→</span></button>
    </form>
  );
}
