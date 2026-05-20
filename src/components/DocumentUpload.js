import React from "react";

function DocumentUpload({ applicants, setApplicants, currentIndex, next }) {

  const data = applicants[currentIndex] || {};

  const handleFile = (e, type) => {
    const file = e.target.files[0];
    if (!file) return;

    const preview = URL.createObjectURL(file);

    setApplicants((prev) => {
      const updated = [...prev];
      updated[currentIndex] = {
        ...updated[currentIndex],
        [`${type}File`]: file,
        [`${type}Preview`]: preview,
      };
      return updated;
    });
  };

  return (
    <div style={container}>
      <div style={card}>

        <h2>Upload Documents</h2>

        {["aadhaar", "pan", "other"].map(type => (
          <div key={type} style={box}>
            <p>{type.toUpperCase()}</p>
            <input type="file" onChange={(e) => handleFile(e, type)} />

            {data[`${type}Preview`] && (
              <img src={data[`${type}Preview`]} style={img} alt="" />
            )}
          </div>
        ))}

        <button onClick={next} style={button}>Continue →</button>

      </div>
    </div>
  );
}

const container = { display: "flex", justifyContent: "center", padding: "30px" };
const card = { width: "600px", background: "#fff", padding: "30px", borderRadius: "10px" };
const box = { border: "1px dashed #ccc", padding: "15px", marginBottom: "15px" };
const img = { width: "100px", marginTop: "10px" };
const button = { width: "100%", padding: "12px", background: "#003366", color: "white", marginTop: "20px" };

export default DocumentUpload;
