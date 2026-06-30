import type { Tab } from "../types";

type TabsProps = {
  activeTab: Tab;
  onChange: (tab: Tab) => void;
};

function Tabs({ activeTab, onChange }: TabsProps) {
  return (
    <nav className="tabs" aria-label="Main sections">
      <button
        type="button"
        className={activeTab === "ask-database" ? "active" : ""}
        onClick={() => onChange("ask-database")}
      >
        Ask Database
      </button>

      <button
        type="button"
        className={activeTab === "upload-paper" ? "active" : ""}
        onClick={() => onChange("upload-paper")}
      >
        Upload Paper
      </button>

      <button
        type="button"
        className={activeTab === "stored-papers" ? "active" : ""}
        onClick={() => onChange("stored-papers")}
      >
        Stored Papers
      </button>
    </nav>
  );
}

export default Tabs;