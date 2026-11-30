import { Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import Candidates from "./pages/Candidates";
import Screening from "./pages/AIScreening";
import CandidateProfile from "./pages/CandidateProfile";
import AIShortlist from "./pages/AIShortlist";
import CandidateReport from "./pages/CandidateReport";
import Reports from "./pages/Reports";
import InterviewManagement from "./pages/InterviewManagement";
import Interviewers from "./pages/Interviewers";
import OfferLetters from "./pages/OfferLetters";
import HRAssistant from "./pages/HRAssistant";

import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";
import ProtectedRoute from "./components/ProtectedRoute";

import CandidateDashboard from "./pages/candidate/CandidateDashboard";
import CandidateUploadResume from "./pages/candidate/CandidateUploadResume";
import CandidateJobs from "./pages/candidate/CandidateJobs";
import CandidateApplications from "./pages/candidate/CandidateApplications";

import JobManagement from "./pages/hr/JobManagement";
import JobApplicants from "./pages/hr/JobApplicants";

export default function RoutesFile() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* HR dashboard (existing pages, now guarded) */}
      <Route path="/" element={<ProtectedRoute role="hr"><Dashboard /></ProtectedRoute>} />
      <Route path="/candidates" element={<ProtectedRoute role="hr"><Candidates /></ProtectedRoute>} />
      <Route path="/screening" element={<ProtectedRoute role="hr"><Screening /></ProtectedRoute>} />
      <Route path="/candidate/:id" element={<ProtectedRoute role="hr"><CandidateProfile /></ProtectedRoute>} />
      <Route path="/shortlist" element={<ProtectedRoute role="hr"><AIShortlist /></ProtectedRoute>} />
      <Route path="/reports" element={<ProtectedRoute role="hr"><Reports /></ProtectedRoute>} />
      <Route path="/reports/:candidateId" element={<ProtectedRoute role="hr"><CandidateReport /></ProtectedRoute>} />
      <Route path="/interviews" element={<ProtectedRoute role="hr"><InterviewManagement /></ProtectedRoute>} />
      <Route path="/interviewers" element={<ProtectedRoute role="hr"><Interviewers /></ProtectedRoute>} />
      <Route path="/offers" element={<ProtectedRoute role="hr"><OfferLetters /></ProtectedRoute>} />
      <Route path="/assistant" element={<ProtectedRoute role="hr"><HRAssistant /></ProtectedRoute>} />

      {/* HR job management + applicant review (new) */}
      <Route path="/hr/jobs" element={<ProtectedRoute role="hr"><JobManagement /></ProtectedRoute>} />
      <Route path="/hr/jobs/:jobId/applications" element={<ProtectedRoute role="hr"><JobApplicants /></ProtectedRoute>} />

      {/* Candidate portal (new) */}
      <Route path="/candidate" element={<ProtectedRoute role="candidate"><CandidateDashboard /></ProtectedRoute>} />
      <Route path="/candidate/upload" element={<ProtectedRoute role="candidate"><CandidateUploadResume /></ProtectedRoute>} />
      <Route path="/candidate/jobs" element={<ProtectedRoute role="candidate"><CandidateJobs /></ProtectedRoute>} />
      <Route path="/candidate/applications" element={<ProtectedRoute role="candidate"><CandidateApplications /></ProtectedRoute>} />

      <Route path="*" element={<h1>404 Not Found</h1>} />
    </Routes>
  );
}
