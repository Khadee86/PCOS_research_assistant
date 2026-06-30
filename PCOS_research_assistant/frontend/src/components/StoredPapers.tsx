import { useEffect, useState } from "react";
import { askQuestionFromPaper, getStoredPapers } from "../api/client";
import type { AskResponse, Paper } from "../types";
import JsonToggle from "./JsonToggle";
import SourcesList from "./SourcesList";

type StoredPapersProps = {
  refreshKey: number;
  onError: (message: string) => void;
};

function StoredPapers({ refreshKey, onError }: StoredPapersProps) {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null);
  const [paperQuestion, setPaperQuestion] = useState("What are the key findings of this paper?");
  const [paperNResults, setPaperNResults] = useState(6);
  const [paperAnswer, setPaperAnswer] = useState<AskResponse | null>(null);
  const [loadingPapers, setLoadingPapers] = useState(false);
  const [loadingPaperAnswer, setLoadingPaperAnswer] = useState(false);

  useEffect(() => {
    async function loadPapers() {
      try {
        setLoadingPapers(true);
        onError("");

        const data = await getStoredPapers();
        setPapers(data);
      } catch {
        onError("Could not load stored papers.");
      } finally {
        setLoadingPapers(false);
      }
    }

    loadPapers();
  }, [refreshKey, onError]);

  function selectPaper(paper: Paper) {
    setSelectedPaper(paper);
    setPaperAnswer(null);
    onError("");
  }

  async function handleAskPaper() {
    if (!selectedPaper) {
      onError("Select a paper first.");
      return;
    }

    if (!paperQuestion.trim()) {
      onError("Please enter a question about the selected paper.");
      return;
    }

    try {
      setLoadingPaperAnswer(true);
      setPaperAnswer(null);
      onError("");

      const data = await askQuestionFromPaper({
        question: paperQuestion,
        paper_id: selectedPaper.paper_id,
        n_results: paperNResults
      });

      setPaperAnswer(data);
    } catch {
      onError("Could not get a paper-specific answer. Check that /ask supports scope: paper.");
    } finally {
      setLoadingPaperAnswer(false);
    }
  }

  return (
    <section className="workspace">
      <div className="workspace-header row">
        <div>
          <h2>Stored papers</h2>
          <p>Select one paper to ask questions from that paper only.</p>
        </div>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Paper name</th>
              <th>Author</th>
              <th>Year</th>
            </tr>
          </thead>

          <tbody>
            {papers.map((paper) => (
              <tr
                key={paper.paper_id}
                className={selectedPaper?.paper_id === paper.paper_id ? "selected-row" : ""}
                onClick={() => selectPaper(paper)}
              >
                <td>{paper.title || "Untitled paper"}</td>
                <td>{paper.author || "Unknown author"}</td>
                <td>{paper.year || "Unknown year"}</td>
              </tr>
            ))}
          </tbody>
        </table>

        {papers.length === 0 && !loadingPapers && (
          <p className="empty-table">No papers loaded yet.</p>
        )}

        {loadingPapers && <p className="empty-table">Loading stored papers...</p>}
      </div>

      <div className="paper-question-panel">
        {selectedPaper ? (
          <>
            <p className="question-label">Selected paper</p>
            <h3>{selectedPaper.title}</h3>
            <p className="muted">
              {selectedPaper.author || "Unknown author"} · {selectedPaper.year || "Unknown year"}
            </p>

            <div className="answer-area paper-answer-area">
              {loadingPaperAnswer ? (
                <div className="empty-state">
                  <p>Searching this paper and generating an answer...</p>
                </div>
              ) : paperAnswer ? (
                <div className="response">
                  <p className="question-label">Question</p>
                  <p className="question-text">{paperAnswer.question}</p>

                  <p className="question-label">Answer</p>
                  <div className="answer-text">
                    {paperAnswer.answer.split("\n").map((line, index) => (
                      <p key={index}>{line}</p>
                    ))}
                  </div>

                  <div className="mini-meta">
                    <span>Retrieved: {paperAnswer.retrieved_matches}</span>
                    <span>Relevant: {paperAnswer.relevant_matches}</span>
                    <span>Scope: {paperAnswer.scope}</span>
                  </div>

                  <SourcesList sources={paperAnswer.sources} />
                  <JsonToggle data={paperAnswer} />
                </div>
              ) : (
                <div className="empty-state">
                  <p>Ask a question about the selected paper.</p>
                </div>
              )}
            </div>

            <div className="composer">
              <textarea
                value={paperQuestion}
                onChange={(event) => setPaperQuestion(event.target.value)}
                placeholder="Ask a question about the selected paper..."
                rows={3}
              />

              <div className="composer-footer">
                <label>
                  Sources
                  <input
                    type="number"
                    min={1}
                    max={10}
                    value={paperNResults}
                    onChange={(event) => setPaperNResults(Number(event.target.value))}
                  />
                </label>

                <button
                  className="send-button"
                  type="button"
                  onClick={handleAskPaper}
                  disabled={loadingPaperAnswer}
                >
                  {loadingPaperAnswer ? "Searching..." : "Ask Paper"}
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="empty-state">
            <p>Select a paper from the table to ask paper-specific questions.</p>
          </div>
        )}
      </div>
    </section>
  );
}

export default StoredPapers;