import AppShell from "../components/AppShell";
import ChatBox from "../components/ChatBox";

function ChatPage() {
  return (
    <AppShell>
      <div className="chat-layout">
        <aside className="sidebar">
          <h3>Topics</h3>
          <ul className="sidebar-list">
            <li className="sidebar-chip">📘 Fractions</li>
            <li className="sidebar-chip">🧮 Algebra</li>
            <li className="sidebar-chip">📐 Geometry</li>
            <li className="sidebar-chip">📏 Trigonometry</li>
          </ul>

          <h3 className="sidebar-heading-spaced">Progress</h3>
          <ul className="sidebar-list">
            <li className="sidebar-chip">📊 Weekly Summary</li>
          </ul>

          <h3 className="sidebar-heading-spaced">Quiz</h3>
          <ul className="sidebar-list">
            <li className="sidebar-chip">📝 Start Practice Quiz</li>
          </ul>
        </aside>

        <ChatBox />
      </div>
    </AppShell>
  );
}

export default ChatPage;
