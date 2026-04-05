import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function ResumeDetail() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/api/resumes/${id}/`)
      .then((res) => res.json())
      .then((data) => {
        setResume(data);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [id]);

  if (loading) return <p>Loading resume details...</p>;
  if (!resume) return <p>Resume not found.</p>;

  return (
    <div>
      <button className="back-btn" onClick={() => navigate(-1)}>⬅ Back</button>

      <h2>Resume Details</h2>

      <p><b>Name:</b> {resume.name}</p>
      <p><b>Email:</b> {resume.email}</p>
      <p><b>Phone:</b> {resume.phone}</p>
      <p><b>Skills:</b> {resume.skills}</p>
      <p><b>ATS Score:</b> {resume.score}</p>
      <p><b>Status:</b> {resume.parse_status}</p>
      <p><b>Uploaded At:</b> {resume.uploaded_at}</p>

      <hr />

      <button
        onClick={() =>
          window.open(
            `http://127.0.0.1:8000/api/resumes/${id}/download/`,
            "_blank"
          )
        }
      >
        Download Resume
      </button>
    </div>
  );
}

export default ResumeDetail;
