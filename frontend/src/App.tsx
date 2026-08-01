import { NavLink, Route, Routes } from "react-router-dom";
import UploadResume from "./pages/UploadResume";
import Interview from "./pages/Interview";
import Dashboard from "./pages/Dashboard";

export default function App() {
  return (
    <div className="app-shell">
      <nav className="nav">
        <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
          Upload resume
        </NavLink>
        <NavLink to="/interview" className={({ isActive }) => (isActive ? "active" : "")}>
          Interview
        </NavLink>
        <NavLink to="/dashboard" className={({ isActive }) => (isActive ? "active" : "")}>
          Dashboard
        </NavLink>
      </nav>

      <Routes>
        <Route path="/" element={<UploadResume />} />
        <Route path="/interview" element={<Interview />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </div>
  );
}
