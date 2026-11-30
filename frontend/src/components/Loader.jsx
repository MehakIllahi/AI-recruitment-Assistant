import "../styles/loader.css";

/** Small inline spinner, e.g. inside a button while a request is in flight. */
export function InlineLoader({ text = "Loading…" }) {
  return (
    <span className="inline-loader">
      <span className="spinner-sm" />
      {text}
    </span>
  );
}

/** Full-panel loader for a page/section waiting on data. */
export function PageLoader({ text = "Loading…" }) {
  return (
    <div className="page-loader">
      <span className="spinner-lg" />
      <p>{text}</p>
    </div>
  );
}
