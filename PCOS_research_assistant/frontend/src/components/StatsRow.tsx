import { useEffect, useState } from "react";
import { getVectorStats } from "../api/client";
import type { VectorStats } from "../types";

type StatsRowProps = {
  refreshKey: number;
  onError: (message: string) => void;
};

function StatsRow({ refreshKey, onError }: StatsRowProps) {
  const [stats, setStats] = useState<VectorStats | null>(null);

  useEffect(() => {
    async function loadStats() {
      try {
        const data = await getVectorStats();
        setStats(data);
      } catch {
        onError("Could not load database stats. Make sure the FastAPI backend is running.");
      }
    }

    loadStats();
  }, [refreshKey, onError]);

  return (
    <section className="stats-row">
      <div>
        <span>Stored papers</span>
        <strong>{stats ? stats.paper_count : "—"}</strong>
      </div>

      <div>
        <span>Embedded chunks</span>
        <strong>{stats ? stats.collection_count : "—"}</strong>
      </div>

      <div>
        <span>Embeddings</span>
        <strong>BiomedBERT</strong>
      </div>

      <div>
        <span>Database</span>
        <strong>ChromaDB</strong>
      </div>
    </section>
  );
}

export default StatsRow;