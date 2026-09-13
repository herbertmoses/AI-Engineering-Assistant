import { useEffect, useState } from "react";
import axios from "axios";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid
} from "recharts";
import "./App.css";

function App() {
  const [tab, setTab] = useState("chat");
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);

//   const askAI = async () => {
//     const res = await axios.post("http://localhost:3001/ask", { query });
//     setResponse(res.data.data || res.data);
//     loadMetrics();
//   };
    const askAI = async () => {
    if (!query.trim() || loading) {
        return;
    }

    setLoading(true);

    try {
        const res = await axios.post(
            "http://localhost:3001/ask",
            { query }
        );

        setResponse(res.data.data || res.data);
        loadMetrics();

    } catch (err) {
        console.error("AI request error:", err);

        setResponse({
            answer: "Sorry, an error occurred while getting the AI response."
        });

    } finally {
        setLoading(false);
        }
    };


//   const loadMetrics = async () => {
//     const res = await axios.get("http://localhost:8001/metrics");
//     setMetrics(res.data);
//   };

  const loadMetrics = async () => {
      try {
        const res = await axios.get("http://127.0.0.1:8001/metrics");
        console.log("Metrics API:", res.data);
        setMetrics(res.data);
      } catch (err) {
        console.error("Metrics error:", err);
        setMetrics({
          total_requests: 0,
          avg_response_time_sec: 0,
          recent_runs: []
        });
      }
    };

  useEffect(() => {
    loadMetrics();
  }, []);

  return (
    <div className="container">
      <h1>AI Engineering Assistant</h1>

      <div className="tabs">
        <button onClick={() => setTab("chat")}>Chat</button>
        <button onClick={() => setTab("dashboard")}>Dashboard</button>
      </div>

      {tab === "chat" && (
        <>
          <textarea
            rows="4"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask something..."
          />
{/*           <button onClick={askAI}>Ask AI</button> */}
            <button
                onClick={askAI}
                disabled={loading}
            >
                {loading ? "Loading..." : "Ask AI"}
            </button>

            {loading && (
            <div className="loading">
                <div className="spinner"></div>
                <span>AI is processing your request...</span>
            </div>
        )}

{/*           {response.cached && <p> Served from cache </p>} */}
{/*           {response && ( */}
{/*             <div className="result"> */}
{/*               <pre>{response.answer}</pre> */}
{/*             </div> */}
{/*           )} */}

        {response && (
          <div className="result">

            {response.cached && (
              <span
                style={{
                  background: "#d4edda",
                  color: "#155724",
                  padding: "6px 10px",
                  borderRadius: "8px",
                  display: "inline-block",
                  marginBottom: "10px"
                }}
              >
                ⚡ Served from cache
              </span>
            )}
            <pre>{response.answer}</pre>

          </div>
        )}

        </>
      )}

{/*       {tab === "dashboard" && metrics && ( */}
{/*         <div className="result"> */}
{/*           <h3>Total Requests: {metrics.total_requests}</h3> */}
{/*           <h3>Avg Response Time: {metrics.avg_response_time_sec}s</h3> */}

{/*           <LineChart */}
{/*             width={700} */}
{/*             height={300} */}
{/*             data={metrics.recent_runs} */}
{/*           > */}
{/*             <CartesianGrid strokeDasharray="3 3" /> */}
{/*             <XAxis dataKey="timestamp" hide /> */}
{/*             <YAxis /> */}
{/*             <Tooltip /> */}
{/*             <Line type="monotone" dataKey="duration_sec" /> */}
{/*           </LineChart> */}

{/*           <h3>Recent Runs</h3> */}
{/*           {metrics.recent_runs.map((run, i) => ( */}
{/*             <div key={i}> */}
{/*               {run.query} — {run.duration_sec}s */}
{/*             </div> */}
{/*           ))} */}
{/*         </div> */}
{/*       )} */}
      {tab === "dashboard" && (
        <div className="result">
        <h3>Total Requests: {metrics?.total_requests || 0}</h3>
        <h3>Avg Response Time: {metrics?.avg_response_time_sec || 0}s</h3>

        {metrics?.recent_runs?.map((run,i)=>(
        <div key={i}>
        {run.query} - {run.duration_sec}s
        </div>
        ))}
        </div>
        )}
    </div>
  );
}

export default App;