import type { Source } from "../types";

type SourcesListProps = {
  sources: Source[];
};

function SourcesList({ sources }: SourcesListProps) {
  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <div className="sources">
      <h3>Sources</h3>

      <div className="source-list">
        {sources.map((source, index) => (
          <div className="source-item" key={`${source.paper_id}-${source.chunk_id}-${index}`}>
            <div>
              <span className="source-index">{index + 1}</span>
            </div>

            <div>
              <p className="source-title">{source.title || "Untitled paper"}</p>

              <p className="source-meta">
                {source.year || "Unknown year"}
                {typeof source.similarity_score === "number" && (
                  <> · Similarity {source.similarity_score.toFixed(3)}</>
                )}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SourcesList;