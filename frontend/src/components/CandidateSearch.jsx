export default function CandidateSearch({ candidates, setFiltered }) {
  function search(e) {
    const value = e.target.value.toLowerCase();

    const data = candidates.filter(
      (item) =>
        item.name.toLowerCase().includes(value) ||
        item.skills.toLowerCase().includes(value),
    );

    setFiltered(data);
  }

  return (
    <input
      className="form-control mb-3"
      placeholder="Search Candidate"
      onChange={search}
    />
  );
}
