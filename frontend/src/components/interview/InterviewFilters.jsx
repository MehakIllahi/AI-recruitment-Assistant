export default function InterviewFilters({ search, date, onDateChange, onReset }) {
  return (
    <div className="mb-3 d-flex flex-wrap gap-2 align-items-center">
      <input
        className="form-control"
        style={{ maxWidth: 280 }}
        placeholder="Search Job Title..."
        value={search.text}
        onChange={(e) => search.onChange(e.target.value)}
      />

      <input
        type="date"
        className="form-control"
        style={{ maxWidth: 200 }}
        value={date}
        onChange={(e) => onDateChange(e.target.value)}
      />

      <button className="btn btn-outline-secondary" onClick={onReset}>
        Reset
      </button>
    </div>
  );
}
