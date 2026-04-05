import { useEffect, useState } from "react";

function ResumeList() {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [ordering, setOrdering] = useState("-uploaded_at");

  const PAGE_SIZE = 5;

  useEffect(() => {
    setLoading(true);

    fetch(
      `http://127.0.0.1:8000/api/resumes/?page=${page}&ordering=${ordering}`
    )
      .then((res) => res.json())
      .then((data) => {
        setResumes(data.results || []);
        setLoading(false);
      })
      .catch(() => {
        setResumes([]);
        setLoading(false);
      });
  }, [page, ordering]);

  if (loading) return <p>Loading resumes...</p>;

  return (
    <div style={{ marginTop: "40px" }}>
      <h2>Uploaded Resumes</h2>

      {/* 🔹 SORT DROPDOWN */}
      <div style={{ marginBottom: "10px" }}>
        <label>
          Sort by:{" "}
          <select
            value={ordering}
            onChange={(e) => {
              setPage(1);
              setOrdering(e.target.value);
            }}
          >
            <option value="-uploaded_at">Latest Uploads</option>
            <option value="uploaded_at">Oldest Uploads</option>
            <option value="-score">Highest Score</option>
            <option value="score">Lowest Score</option>
          </select>
        </label>
      </div>

      {resumes.length === 0 ? (
        <p>No resumes found.</p>
      ) : (
        <>
          <table border="1" cellPadding="10" width="100%">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Score</th>
                <th>Uploaded At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {resumes.map((resume) => (
                <tr key={resume.id}>
                  <td>{resume.name || "-"}</td>
                  <td>{resume.email || "-"}</td>
                  <td>{resume.score ?? "-"}</td>
                  <td>{resume.uploaded_at}</td>
                  <td>
                    <a
                      href={`http://127.0.0.1:8000/api/resumes/${resume.id}/`}
                      target="_blank"
                    >
                      View
                    </a>{" "}
                    |{" "}
                    <a
                      href={`http://127.0.0.1:8000/api/resumes/${resume.id}/download/`}
                    >
                      Download
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* PAGINATION */}
          <div className="pagination">
            <button
              onClick={() => setPage((p) => p - 1)}
              disabled={page === 1}
            >
              Previous
            </button>

            <span style={{ margin: "0 10px" }}>Page {page}</span>

            <button
              onClick={() => setPage((p) => p + 1)}
              disabled={resumes.length < PAGE_SIZE}
            >
              Next
            </button>
          </div>
        </>
      )}
    </div>
  );
}

export default ResumeList;
