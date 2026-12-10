import { useEffect, useState } from "react";

export default function App() {
  const [message, setMessage] = useState("Connecting to the Streamlit backend…");
  const [error, setError] = useState("");
  const [status, setStatus] = useState("Connecting");

  useEffect(() => {
    let active = true;

    fetch("/api/hello")
      .then(async (response) => {
        const result = await response.json();
        if (!response.ok) {
          throw new Error(result.error || "The backend request failed.");
        }
        return result;
      })
      .then((result) => {
        if (active) {
          setMessage(result.message);
          setStatus("Connected");
        }
      })
      .catch((requestError) => {
        if (active) {
          setError(requestError.message || "Could not reach the backend.");
          setStatus("Backend unavailable");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="hello-card">
      <span className="eyebrow">React frontend · Streamlit backend</span>
      <h1>Hello, world!</h1>
      <p className="message" aria-live="polite">
        {error || message}
      </p>
      <span className={`status ${error ? "status-error" : ""}`}>{status}</span>
    </main>
  );
}
