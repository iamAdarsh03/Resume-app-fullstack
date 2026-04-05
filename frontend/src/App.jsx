import "./styles.css";
import { Routes, Route } from "react-router-dom";
import ResumeUpload from "./components/ResumeUpload";
import ResumeList from "./components/ResumeList";
import ResumeDetail from "./components/ResumeDetail";

function App() {
  return (
    <div className="container">
      <h1>Resume Parser / Mini ATS</h1>

      <Routes>
        <Route
          path="/"
          element={
            <>
              <ResumeUpload />
              <ResumeList />
            </>
          }
        />

        <Route path="/resumes/:id" element={<ResumeDetail />} />
      </Routes>
    </div>
  );
}

export default App;
