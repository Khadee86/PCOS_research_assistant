import { useCallback, useState } from "react";
import "./App.css";
import AskDatabase from "./components/AskDatabase";
import StatsRow from "./components/StatsRow";
import StoredPapers from "./components/StoredPapers";
import Tabs from "./components/Tabs";
import UploadPaper from "./components/UploadPaper";
import type { Tab } from "./types";

function App() {
  const [activeTab, setActiveTab] = useState<Tab>("ask-database");
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const handleError = useCallback((message: string) => {
    setError(message);
  }, []);

  function handlePaperSaved() {
    setRefreshKey((currentKey) => currentKey + 1);
  }

  return (
    <main className="page">
      <header className="topbar">
        <div>
          <h1>PCOS Research Assistant</h1>
        </div>
      </header>

      <StatsRow refreshKey={refreshKey} onError={handleError} />

      <Tabs activeTab={activeTab} onChange={setActiveTab} />

      {error && <p className="error">{error}</p>}

      {activeTab === "ask-database" && <AskDatabase onError={handleError} />}

      {activeTab === "upload-paper" && (
        <UploadPaper onPaperSaved={handlePaperSaved} onError={handleError} />
      )}

      {activeTab === "stored-papers" && (
        <StoredPapers refreshKey={refreshKey} onError={handleError} />
      )}
    </main>
  );
}

export default App;