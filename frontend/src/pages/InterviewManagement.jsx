import { useEffect, useState } from "react";

import { getInterviews } from "../services/interviewService";

import InterviewStats from "../components/interview/InterviewStats";
import InterviewFilters from "../components/interview/InterviewFilters";
import InterviewTable from "../components/interview/InterviewTable";
import ScheduleInterviewModal from "../components/interview/ScheduleInterviewModal";
import Layout from "../components/Layout";
import { PageLoader } from "../components/Loader";

import "../styles/interview.css";

export default function InterviewManagement() {
  const [interviews, setInterviews] = useState([]);

  const [filtered, setFiltered] = useState([]);

  const [searchText, setSearchText] = useState("");
  const [dateFilter, setDateFilter] = useState("");

  const [scheduleModal, setScheduleModal] = useState({
    show: false,
    round: "Round 1",
    presetCandidate: null,
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInterviews();
  }, []);

  // Re-apply both the text and date filters whenever the underlying data
  // or either filter value changes, so they combine instead of overwriting
  // each other.
  useEffect(() => {
    applyFilters(interviews, searchText, dateFilter);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [interviews, searchText, dateFilter]);

  const loadInterviews = async () => {
    setLoading(true);
    const data = await getInterviews();

    setInterviews(data);
    setLoading(false);
  };

  const applyFilters = (data, text, date) => {
    let result = data;

    if (text) {
      result = result.filter((i) =>
        i.job_title.toLowerCase().includes(text.toLowerCase()),
      );
    }

    if (date) {
      result = result.filter((i) => i.interview_date === date);
    }

    setFiltered(result);
  };

  const handleReset = () => {
    setSearchText("");
    setDateFilter("");
  };

  return (
    <Layout>
      <div className="container-fluid">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <h2>Interview Management</h2>

          <div className="d-flex gap-2">
            <button
              className="btn btn-primary"
              onClick={() =>
                setScheduleModal({
                  show: true,
                  round: "Round 1",
                  presetCandidate: null,
                })
              }
            >
              Schedule Interview (Round 1)
            </button>
          </div>
        </div>

        <InterviewStats interviews={interviews} />

        <InterviewFilters
          search={{ text: searchText, onChange: setSearchText }}
          date={dateFilter}
          onDateChange={setDateFilter}
          onReset={handleReset}
        />

        {loading ? (
          <PageLoader text="Loading interviews…" />
        ) : (
          <InterviewTable
            interviews={filtered}
            reload={loadInterviews}
            onScheduleNew={(candidate, round) =>
              setScheduleModal({ show: true, round, presetCandidate: candidate })
            }
          />
        )}

        <ScheduleInterviewModal
          show={scheduleModal.show}
          onClose={() =>
            setScheduleModal((prev) => ({ ...prev, show: false }))
          }
          reload={loadInterviews}
          round={scheduleModal.round}
          presetCandidate={scheduleModal.presetCandidate}
        />
      </div>
    </Layout>
  );
}
