function ResultDisplay({ result, loading }) {
  if (!result) {
    return null
  }

  return (
    <div className="result-container">
      <div className="result-answer">
        <h3>Answer</h3>
        <p>{result.answer}</p>
        <div className="processing-time">
          Processing time: {result.processing_time_seconds}s
        </div>
      </div>

      {result.sources && result.sources.length > 0 && (
        <div className="result-sources">
          <h4>References</h4>
          <ul className="sources-list">
            {result.sources.map((source, idx) => (
              <li key={idx} className="source-item">
                <div className="source-file">
                  📄 {source.filename}
                </div>
                <div className="source-path">
                  {source.file_path}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {(!result.sources || result.sources.length === 0) && (
        <div className="no-sources">
          No relevant sources found. Try uploading more documents.
        </div>
      )}
    </div>
  )
}

export default ResultDisplay
