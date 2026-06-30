import { useState } from "react";

type JsonToggleProps = {
  data: unknown;
};

function JsonToggle({ data }: JsonToggleProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <div className="json-toggle-row">
        <button
          className="ghost-button"
          type="button"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? "Hide JSON" : "View JSON"}
        </button>
      </div>

      {isOpen && (
        <pre className="json-block">
          {JSON.stringify(data, null, 2)}
        </pre>
      )}
    </>
  );
}

export default JsonToggle;