import { useState } from "react";
import { askQuestionFromDatabase } from "../api/client";
import type { AskResponse } from "../types";
import JsonToggle from "./JsonToggle";
import SourcesList from "./SourcesList";

type AskDatabaseProps = {
  onError: (message: string) => void;
};

function AskDatabase({ onError }: AskDatabaseProps) {
  const [question, setQuestion] = useState(
    "Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?"
  );
  const [nResults, setNResults] = useState(6);
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit() {
    if (!question.trim()) {
      onError("Please enter a question.");
      return;
    }

    try {
      setLoading(true);
      setAnswer(null);
      onError("");

      const data = await askQuestionFromDatabase({
        question,
        n_results: nResults
      });

      setAnswer(data);
    } catch {
      onError("Could not get an answer. Check that /ask is working in the backend.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="workspace">
      <div className="workspace-header">
        <h2>Ask the full database</h2>
        <p>Ask a question across all stored PCOS papers.</p>
      </div>

      <div className="answer-area">
        {loading ? (
          <div className="empty-state">
            <p>Searching papers and generating an evidence-grounded answer...</p>
          </div>
        ) : !answer ? (
          <div className="empty-state">
            <p>Ask a question about the PCOS literature database.</p>

            <div className="prompt-examples">
              <button
                type="button"
                onClick={() =>
                  setQuestion("What does the literature say about insulin resistance in PCOS?")
                }
              >
                Insulin resistance in PCOS
              </button>

              <button
                type="button"
                onClick={() =>
                  setQuestion(
                    "Across the uploaded papers, what evidence is there about the relationship between PCOS, body image, eating disorders, and mental health?"
                  )
                }
              >
                PCOS, body image and mental health
              </button>

              <button
                type="button"
                onClick={() =>
                  setQuestion("What research gaps are mentioned across the PCOS papers?")
                }
              >
                Research gaps
              </button>
            </div>
          </div>
        ) : (
          <div className="response">
            <p className="question-label">Question</p>
            <p className="question-text">{answer.question}</p>

            <p className="question-label">Answer</p>
            <div className="answer-text">
              {answer.answer.split("\n").map((line, index) => (
                <p key={index}>{line}</p>
              ))}
            </div>

            <div className="mini-meta">
              <span>Retrieved: {answer.retrieved_matches}</span>
              <span>Relevant: {answer.relevant_matches}</span>
              <span>Scope: {answer.scope}</span>
            </div>

            <SourcesList sources={answer.sources} />
            <JsonToggle data={answer} />
          </div>
        )}
      </div>

      <div className="composer">
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask a question across the PCOS database..."
          rows={3}
        />

        <div className="composer-footer">
          <label>
            Sources
            <input
              type="number"
              min={1}
              max={10}
              value={nResults}
              onChange={(event) => setNResults(Number(event.target.value))}
            />
          </label>

          <button
            className="send-button"
            type="button"
            onClick={handleSubmit}
            disabled={loading}
          >
            {loading ? "Searching..." : "Ask"}
          </button>
        </div>
      </div>
    </section>
  );
}

export default AskDatabase;