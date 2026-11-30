export default function InterviewStats({ interviews }) {
  const scheduled = interviews.filter((i) => i.status === "Scheduled").length;

  const completed = interviews.filter((i) => i.status === "Completed").length;

  const cancelled = interviews.filter((i) => i.status === "Cancelled").length;

  return (
    <div className="row mb-4">
      <div className="col-md-3">
        <div className="card shadow-sm">
          <div className="card-body">
            <h5>Total Interviews</h5>

            <h3>{interviews.length}</h3>
          </div>
        </div>
      </div>

      <div className="col-md-3">
        <div className="card shadow-sm">
          <div className="card-body">
            <h5>Scheduled</h5>

            <h3>{scheduled}</h3>
          </div>
        </div>
      </div>

      <div className="col-md-3">
        <div className="card shadow-sm">
          <div className="card-body">
            <h5>Completed</h5>

            <h3>{completed}</h3>
          </div>
        </div>
      </div>

      <div className="col-md-3">
        <div className="card shadow-sm">
          <div className="card-body">
            <h5>Cancelled</h5>

            <h3>{cancelled}</h3>
          </div>
        </div>
      </div>
    </div>
  );
}
